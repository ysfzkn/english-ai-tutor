"""Vocabulary card and spaced repetition schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import Field

from src.schemas.common import BaseSchema, TimestampSchema, UUIDSchema


class VocabularyCardCreate(BaseSchema):
    """Schema for creating a vocabulary card."""

    word: str = Field(min_length=1, max_length=100)
    definition: str = Field(min_length=1)
    examples: list[str] = Field(default_factory=list)
    pronunciation_url: str | None = None
    image_url: str | None = None
    part_of_speech: str | None = Field(None, max_length=50)
    phonetic: str | None = Field(None, max_length=100)


class VocabularyCardResponse(UUIDSchema, TimestampSchema):
    """Vocabulary card with SM-2 metadata."""

    user_id: UUID
    word: str
    definition: str
    examples: list[str]
    pronunciation_url: str | None
    image_url: str | None
    part_of_speech: str | None
    phonetic: str | None

    # SM-2 fields
    ease_factor: float
    interval_days: int
    repetitions: int
    next_review: datetime


class CardReviewRequest(BaseSchema):
    """Schema for submitting a vocabulary card review.

    Quality ratings follow SM-2 algorithm:
        0: Complete blackout
        1: Incorrect, recognized when shown
        2: Incorrect, easy to recall when shown
        3: Correct with difficulty
        4: Correct with hesitation
        5: Perfect recall
    """

    quality: int = Field(ge=0, le=5, description="SM-2 quality rating")
    time_spent_ms: int | None = Field(None, ge=0)


class CardReviewResponse(UUIDSchema):
    """Response after reviewing a card."""

    card_id: UUID
    quality: int
    new_interval_days: int
    new_ease_factor: float
    next_review: datetime
    reviewed_at: datetime


class VocabularyStatsResponse(BaseSchema):
    """Vocabulary learning statistics."""

    total_cards: int
    cards_due: int
    cards_learned: int  # repetitions > 0
    cards_mastered: int  # repetitions >= 5
    average_ease_factor: float
    review_streak_days: int
