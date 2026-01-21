"""Vocabulary card models with SM-2 spaced repetition fields."""

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import ForeignKey, Index, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from src.models.user import User


class VocabularyCard(Base, UUIDMixin, TimestampMixin):
    """Vocabulary flashcard with SM-2 spaced repetition metadata.

    SM-2 Algorithm Fields:
        ease_factor: Multiplier for interval calculation (min 1.3)
        interval_days: Days until next review
        repetitions: Successful review streak count
        next_review: Scheduled review timestamp
    """

    __tablename__ = "vocabulary_cards"

    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    word: Mapped[str] = mapped_column(String(100), nullable=False)
    definition: Mapped[str] = mapped_column(Text, nullable=False)
    examples: Mapped[list[str]] = mapped_column(JSONB, default=list)
    pronunciation_url: Mapped[str | None] = mapped_column(Text)
    image_url: Mapped[str | None] = mapped_column(Text)
    part_of_speech: Mapped[str | None] = mapped_column(String(50))
    phonetic: Mapped[str | None] = mapped_column(String(100))

    # SM-2 spaced repetition fields
    ease_factor: Mapped[float] = mapped_column(default=2.5)
    interval_days: Mapped[int] = mapped_column(default=1)
    repetitions: Mapped[int] = mapped_column(default=0)
    next_review: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    # Relationships
    user: Mapped["User"] = relationship(back_populates="vocabulary_cards")
    reviews: Mapped[list["CardReview"]] = relationship(
        back_populates="card",
        cascade="all, delete-orphan",
    )

    __table_args__ = (
        Index("idx_vocabulary_next_review", "user_id", "next_review"),
        {"comment": "Vocabulary cards with SM-2 spaced repetition"},
    )


class CardReview(Base, UUIDMixin):
    """Review history for a vocabulary card.

    Quality Ratings (SM-2):
        0: Complete blackout, no recall
        1: Incorrect but recognized when shown
        2: Incorrect but easy to recall when shown
        3: Correct with significant difficulty
        4: Correct with some hesitation
        5: Perfect instant recall
    """

    __tablename__ = "card_reviews"

    card_id: Mapped[UUID] = mapped_column(
        ForeignKey("vocabulary_cards.id", ondelete="CASCADE"),
    )
    quality: Mapped[int] = mapped_column()  # 0-5 SM-2 quality rating
    time_spent_ms: Mapped[int | None] = mapped_column()
    reviewed_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    # Relationships
    card: Mapped["VocabularyCard"] = relationship(back_populates="reviews")

    __table_args__ = (
        Index("idx_card_reviews_card", "card_id"),
    )
