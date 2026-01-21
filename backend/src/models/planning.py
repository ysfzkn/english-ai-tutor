"""Weekly learning plan models."""

from datetime import date
from typing import TYPE_CHECKING, Any
from uuid import UUID

from sqlalchemy import Date, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from src.models.user import User


class WeeklyPlan(Base, UUIDMixin, TimestampMixin):
    """Personalized weekly learning plan with daily tasks."""

    __tablename__ = "weekly_plans"

    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    week_start: Mapped[date] = mapped_column(Date, nullable=False)
    daily_tasks: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, nullable=False)
    goals: Mapped[list[str]] = mapped_column(JSONB, default=list)
    completion_rate: Mapped[float] = mapped_column(default=0.0)

    # Relationships
    user: Mapped["User"] = relationship(back_populates="weekly_plans")

    __table_args__ = (
        UniqueConstraint("user_id", "week_start", name="uq_user_week"),
    )
