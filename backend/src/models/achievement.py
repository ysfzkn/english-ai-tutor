"""Achievement and gamification models."""

from datetime import datetime
from typing import TYPE_CHECKING, Any
from uuid import UUID

from sqlalchemy import ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from src.models.user import User


class AchievementDefinition(Base, UUIDMixin):
    """Achievement template with unlock criteria."""

    __tablename__ = "achievement_definitions"

    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    description: Mapped[str | None] = mapped_column(Text)
    type: Mapped[str] = mapped_column(String(50), nullable=False)  # streak, milestone, mastery
    criteria: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    points: Mapped[int] = mapped_column(default=10)
    icon: Mapped[str | None] = mapped_column(String(50))
    is_secret: Mapped[bool] = mapped_column(default=False)


class UserAchievement(Base, UUIDMixin):
    """User's earned achievements."""

    __tablename__ = "user_achievements"

    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    achievement_id: Mapped[UUID] = mapped_column(ForeignKey("achievement_definitions.id"))
    earned_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    metadata: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)

    # Relationships
    user: Mapped["User"] = relationship(back_populates="achievements")
    achievement: Mapped["AchievementDefinition"] = relationship()

    __table_args__ = (
        UniqueConstraint("user_id", "achievement_id", name="uq_user_achievement"),
    )
