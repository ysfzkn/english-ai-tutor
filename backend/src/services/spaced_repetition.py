"""SM-2 Spaced Repetition Algorithm implementation.

Based on SuperMemo 2 algorithm by Piotr Wozniak.
Optimizes review intervals based on recall quality.
"""

from dataclasses import dataclass
from datetime import datetime, timedelta
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.vocabulary import CardReview, VocabularyCard


@dataclass(frozen=True)
class SM2Result:
    """Result of SM-2 calculation."""

    interval_days: int
    ease_factor: float
    repetitions: int
    next_review: datetime


class SM2Algorithm:
    """SuperMemo 2 algorithm for spaced repetition scheduling.

    Quality ratings:
        0: Complete blackout, no recall at all
        1: Incorrect, but remembered upon seeing answer
        2: Incorrect, but easy to recall when shown
        3: Correct response with significant difficulty
        4: Correct response with some hesitation
        5: Perfect response, instant recall
    """

    MIN_EASE_FACTOR = 1.3
    INITIAL_EASE_FACTOR = 2.5

    @classmethod
    def calculate(
        cls,
        quality: int,
        repetitions: int,
        ease_factor: float,
        interval: int,
    ) -> SM2Result:
        """Calculate next review parameters using SM-2 algorithm.

        Args:
            quality: Recall quality rating (0-5)
            repetitions: Current successful review streak
            ease_factor: Current ease factor (multiplier)
            interval: Current interval in days

        Returns:
            SM2Result with new scheduling parameters.
        """
        if not 0 <= quality <= 5:
            raise ValueError("Quality must be between 0 and 5")

        # Failed recall - reset learning progress
        if quality < 3:
            new_repetitions = 0
            new_interval = 1
        else:
            # Successful recall - increase interval
            new_repetitions = repetitions + 1

            if repetitions == 0:
                new_interval = 1
            elif repetitions == 1:
                new_interval = 6
            else:
                new_interval = round(interval * ease_factor)

        # Update ease factor using SM-2 formula
        new_ease_factor = ease_factor + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
        new_ease_factor = max(cls.MIN_EASE_FACTOR, new_ease_factor)

        next_review = datetime.utcnow() + timedelta(days=new_interval)

        return SM2Result(
            interval_days=new_interval,
            ease_factor=round(new_ease_factor, 2),
            repetitions=new_repetitions,
            next_review=next_review,
        )


class SpacedRepetitionService:
    """Service for managing vocabulary card reviews."""

    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_due_cards(
        self,
        user_id: UUID,
        limit: int = 20,
    ) -> list[VocabularyCard]:
        """Get vocabulary cards due for review."""
        now = datetime.utcnow()
        result = await self._db.execute(
            select(VocabularyCard)
            .where(VocabularyCard.user_id == user_id)
            .where(VocabularyCard.next_review <= now)
            .order_by(VocabularyCard.next_review)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def review_card(
        self,
        card: VocabularyCard,
        quality: int,
        time_spent_ms: int | None = None,
    ) -> SM2Result:
        """Process a card review and update scheduling."""
        result = SM2Algorithm.calculate(
            quality=quality,
            repetitions=card.repetitions,
            ease_factor=card.ease_factor,
            interval=card.interval_days,
        )

        # Update card with new SM-2 values
        card.interval_days = result.interval_days
        card.ease_factor = result.ease_factor
        card.repetitions = result.repetitions
        card.next_review = result.next_review

        # Record review history
        review = CardReview(
            card_id=card.id,
            quality=quality,
            time_spent_ms=time_spent_ms,
        )
        self._db.add(review)

        return result

    async def get_stats(self, user_id: UUID) -> dict:
        """Get vocabulary learning statistics."""
        cards = await self._db.execute(
            select(VocabularyCard).where(VocabularyCard.user_id == user_id)
        )
        all_cards = list(cards.scalars().all())

        now = datetime.utcnow()
        due_count = sum(1 for c in all_cards if c.next_review <= now)
        learned_count = sum(1 for c in all_cards if c.repetitions > 0)
        mastered_count = sum(1 for c in all_cards if c.repetitions >= 5)

        avg_ease = (
            sum(c.ease_factor for c in all_cards) / len(all_cards)
            if all_cards
            else SM2Algorithm.INITIAL_EASE_FACTOR
        )

        return {
            "total_cards": len(all_cards),
            "cards_due": due_count,
            "cards_learned": learned_count,
            "cards_mastered": mastered_count,
            "average_ease_factor": round(avg_ease, 2),
        }
