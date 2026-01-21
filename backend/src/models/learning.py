"""Learning session and exercise models."""

from datetime import datetime
from enum import Enum
from typing import TYPE_CHECKING, Any
from uuid import UUID

from sqlalchemy import ForeignKey, Index, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from src.models.user import User


class SessionStatus(str, Enum):
    """Learning session status."""

    ACTIVE = "active"
    COMPLETED = "completed"
    ABANDONED = "abandoned"


class ExerciseType(str, Enum):
    """Types of learning exercises."""

    FILL_BLANK = "fill_blank"
    MULTIPLE_CHOICE = "multiple_choice"
    MATCHING = "matching"
    REORDER = "reorder"
    TRANSFORM = "transform"
    SPEAKING = "speaking"
    WRITING = "writing"
    LISTENING = "listening"


class SkillType(str, Enum):
    """Language skill categories."""

    SPEAKING = "speaking"
    WRITING = "writing"
    READING = "reading"
    LISTENING = "listening"
    GRAMMAR = "grammar"
    VOCABULARY = "vocabulary"


class LearningSession(Base, UUIDMixin, TimestampMixin):
    """Learning session tracking user's study activity."""

    __tablename__ = "learning_sessions"

    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    session_type: Mapped[str] = mapped_column(String(50), nullable=False)
    module: Mapped[str | None] = mapped_column(String(100))
    skill: Mapped[str | None] = mapped_column(String(50))
    level: Mapped[str | None] = mapped_column(String(10))
    started_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    ended_at: Mapped[datetime | None] = mapped_column()
    duration_seconds: Mapped[int | None] = mapped_column()
    status: Mapped[str] = mapped_column(String(20), default=SessionStatus.ACTIVE.value)
    trace_id: Mapped[str | None] = mapped_column(String(100))

    # Relationships
    user: Mapped["User"] = relationship(back_populates="sessions")
    interactions: Mapped[list["SessionInteraction"]] = relationship(
        back_populates="session",
        cascade="all, delete-orphan",
    )
    summary: Mapped["SessionSummary | None"] = relationship(
        back_populates="session",
        uselist=False,
    )

    __table_args__ = (
        Index("idx_sessions_user_date", "user_id", "started_at"),
    )


class Exercise(Base, UUIDMixin, TimestampMixin):
    """Reusable exercise content for practice."""

    __tablename__ = "exercises"

    type: Mapped[str] = mapped_column(String(50), nullable=False)
    skill: Mapped[str] = mapped_column(String(50), nullable=False)
    level: Mapped[str] = mapped_column(String(10), nullable=False)
    topic: Mapped[str | None] = mapped_column(String(100))
    content: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    correct_answer: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    hints: Mapped[list[str]] = mapped_column(JSONB, default=list)
    difficulty: Mapped[int] = mapped_column(Integer, default=5)
    times_used: Mapped[int] = mapped_column(Integer, default=0)
    avg_accuracy: Mapped[float] = mapped_column(default=0.0)

    __table_args__ = (
        Index("idx_exercises_level_skill", "level", "skill"),
    )


class SessionInteraction(Base, UUIDMixin):
    """Individual interaction within a learning session."""

    __tablename__ = "session_interactions"

    session_id: Mapped[UUID] = mapped_column(
        ForeignKey("learning_sessions.id", ondelete="CASCADE"),
    )
    exercise_id: Mapped[UUID | None] = mapped_column(ForeignKey("exercises.id"))
    interaction_type: Mapped[str] = mapped_column(String(50), nullable=False)
    user_response: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    expected_response: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    is_correct: Mapped[bool | None] = mapped_column()
    score: Mapped[float | None] = mapped_column()
    feedback: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    time_spent_ms: Mapped[int | None] = mapped_column()
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    # Relationships
    session: Mapped["LearningSession"] = relationship(back_populates="interactions")

    __table_args__ = (
        Index("idx_interactions_session", "session_id"),
    )


class SessionSummary(Base, UUIDMixin):
    """Summary of a completed learning session."""

    __tablename__ = "session_summaries"

    session_id: Mapped[UUID] = mapped_column(
        ForeignKey("learning_sessions.id", ondelete="CASCADE"),
        unique=True,
    )
    overall_score: Mapped[float | None] = mapped_column()
    skill_scores: Mapped[dict[str, float]] = mapped_column(JSONB, default=dict)
    mistakes_summary: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, default=list)
    recommendations: Mapped[list[str]] = mapped_column(JSONB, default=list)
    xp_earned: Mapped[int] = mapped_column(Integer, default=0)

    # Relationships
    session: Mapped["LearningSession"] = relationship(back_populates="summary")
