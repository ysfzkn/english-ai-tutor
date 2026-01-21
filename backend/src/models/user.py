"""User, profile, and progress models."""

from datetime import datetime
from typing import TYPE_CHECKING, Any
from uuid import UUID

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from src.models.learning import LearningSession
    from src.models.vocabulary import VocabularyCard
    from src.models.achievement import UserAchievement
    from src.models.planning import WeeklyPlan


class User(Base, UUIDMixin, TimestampMixin):
    """User account with authentication credentials."""

    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    native_language: Mapped[str] = mapped_column(String(10), default="tr")
    is_active: Mapped[bool] = mapped_column(default=True)
    is_verified: Mapped[bool] = mapped_column(default=False)

    # Relationships
    profile: Mapped["UserProfile"] = relationship(back_populates="user", uselist=False)
    progress: Mapped[list["UserProgress"]] = relationship(back_populates="user")
    sessions: Mapped[list["LearningSession"]] = relationship(back_populates="user")
    vocabulary_cards: Mapped[list["VocabularyCard"]] = relationship(back_populates="user")
    achievements: Mapped[list["UserAchievement"]] = relationship(back_populates="user")
    weekly_plans: Mapped[list["WeeklyPlan"]] = relationship(back_populates="user")


class UserProfile(Base, UUIDMixin, TimestampMixin):
    """User learning profile with preferences and goals."""

    __tablename__ = "user_profiles"

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
    )
    current_level: Mapped[str] = mapped_column(String(10), default="A1")
    target_level: Mapped[str | None] = mapped_column(String(10))
    target_exam: Mapped[str | None] = mapped_column(String(50))  # YDS, IELTS, TOEFL
    weak_areas: Mapped[list[str]] = mapped_column(JSONB, default=list)
    learning_preferences: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)
    daily_goal_minutes: Mapped[int] = mapped_column(default=30)
    timezone: Mapped[str] = mapped_column(String(50), default="Europe/Istanbul")

    # Relationships
    user: Mapped["User"] = relationship(back_populates="profile")


class UserProgress(Base, UUIDMixin, TimestampMixin):
    """Per-skill progress tracking with accuracy and streaks."""

    __tablename__ = "user_progress"

    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    skill: Mapped[str] = mapped_column(String(50), nullable=False)
    level: Mapped[str] = mapped_column(String(10), default="A1")
    accuracy: Mapped[float] = mapped_column(default=0.0)
    total_exercises: Mapped[int] = mapped_column(default=0)
    correct_answers: Mapped[int] = mapped_column(default=0)
    streak_days: Mapped[int] = mapped_column(default=0)
    last_practice: Mapped[datetime | None] = mapped_column()
    detailed_metrics: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)

    # Relationships
    user: Mapped["User"] = relationship(back_populates="progress")

    __table_args__ = ({"comment": "Tracks user progress per skill area"},)
