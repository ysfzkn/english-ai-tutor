"""Vocabulary card management with spaced repetition."""

from uuid import UUID

from fastapi import APIRouter, Query
from sqlalchemy import select

from src.api.deps import CurrentUser, DBSession
from src.core.exceptions import AuthorizationError, NotFoundError
from src.models.vocabulary import VocabularyCard
from src.schemas.vocabulary import (
    CardReviewRequest,
    CardReviewResponse,
    VocabularyCardCreate,
    VocabularyCardResponse,
    VocabularyStatsResponse,
)
from src.services.spaced_repetition import SpacedRepetitionService

router = APIRouter()


@router.post("", response_model=VocabularyCardResponse, status_code=201)
async def create_card(
    data: VocabularyCardCreate,
    current_user: CurrentUser,
    db: DBSession,
) -> VocabularyCardResponse:
    """Add a new vocabulary card to the user's deck."""
    card = VocabularyCard(
        user_id=current_user.id,
        **data.model_dump(),
    )
    db.add(card)
    await db.flush()
    return VocabularyCardResponse.model_validate(card)


@router.get("", response_model=list[VocabularyCardResponse])
async def list_cards(
    current_user: CurrentUser,
    db: DBSession,
    limit: int = Query(default=50, le=200),
    offset: int = Query(default=0, ge=0),
) -> list[VocabularyCardResponse]:
    """List user's vocabulary cards with pagination."""
    result = await db.execute(
        select(VocabularyCard)
        .where(VocabularyCard.user_id == current_user.id)
        .order_by(VocabularyCard.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    cards = result.scalars().all()
    return [VocabularyCardResponse.model_validate(c) for c in cards]


@router.get("/due", response_model=list[VocabularyCardResponse])
async def get_due_cards(
    current_user: CurrentUser,
    db: DBSession,
    limit: int = Query(default=20, le=50),
) -> list[VocabularyCardResponse]:
    """Get vocabulary cards due for review.

    Returns cards scheduled for review based on SM-2 algorithm.
    Ordered by urgency (most overdue first).
    """
    sr_service = SpacedRepetitionService(db)
    cards = await sr_service.get_due_cards(current_user.id, limit)
    return [VocabularyCardResponse.model_validate(c) for c in cards]


@router.get("/stats", response_model=VocabularyStatsResponse)
async def get_stats(
    current_user: CurrentUser,
    db: DBSession,
) -> VocabularyStatsResponse:
    """Get vocabulary learning statistics."""
    sr_service = SpacedRepetitionService(db)
    stats = await sr_service.get_stats(current_user.id)
    return VocabularyStatsResponse(**stats, review_streak_days=0)


@router.get("/{card_id}", response_model=VocabularyCardResponse)
async def get_card(
    card_id: UUID,
    current_user: CurrentUser,
    db: DBSession,
) -> VocabularyCardResponse:
    """Get a specific vocabulary card."""
    card = await _get_user_card(db, card_id, current_user.id)
    return VocabularyCardResponse.model_validate(card)


@router.post("/{card_id}/review", response_model=CardReviewResponse)
async def review_card(
    card_id: UUID,
    data: CardReviewRequest,
    current_user: CurrentUser,
    db: DBSession,
) -> CardReviewResponse:
    """Submit a review for a vocabulary card.

    Updates card's SM-2 parameters based on recall quality.
    Quality 0-2 resets the card, 3-5 increases interval.
    """
    card = await _get_user_card(db, card_id, current_user.id)

    sr_service = SpacedRepetitionService(db)
    result = await sr_service.review_card(card, data.quality, data.time_spent_ms)

    return CardReviewResponse(
        id=card.id,
        card_id=card.id,
        quality=data.quality,
        new_interval_days=result.interval_days,
        new_ease_factor=result.ease_factor,
        next_review=result.next_review,
        reviewed_at=result.next_review,  # Use next_review timestamp
    )


@router.delete("/{card_id}", status_code=204)
async def delete_card(
    card_id: UUID,
    current_user: CurrentUser,
    db: DBSession,
) -> None:
    """Delete a vocabulary card."""
    card = await _get_user_card(db, card_id, current_user.id)
    await db.delete(card)


async def _get_user_card(
    db: DBSession,
    card_id: UUID,
    user_id: UUID,
) -> VocabularyCard:
    """Get card belonging to user or raise appropriate error."""
    result = await db.execute(
        select(VocabularyCard).where(VocabularyCard.id == card_id)
    )
    card = result.scalar_one_or_none()

    if not card:
        raise NotFoundError("VocabularyCard", str(card_id))

    if card.user_id != user_id:
        raise AuthorizationError("Not authorized to access this card")

    return card
