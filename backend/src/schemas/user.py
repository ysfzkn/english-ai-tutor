"""User-related schemas for authentication and profile management."""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import EmailStr, Field

from src.schemas.common import BaseSchema, TimestampSchema, UUIDSchema


class UserCreate(BaseSchema):
    """Schema for user registration."""

    email: EmailStr
    name: str = Field(min_length=2, max_length=100)
    password: str = Field(min_length=8, max_length=100)
    native_language: str = Field(default="tr", max_length=10)


class UserLogin(BaseSchema):
    """Schema for user login."""

    email: EmailStr
    password: str


class UserResponse(UUIDSchema, TimestampSchema):
    """User response without sensitive data."""

    email: str
    name: str
    native_language: str
    is_active: bool
    is_verified: bool


class UserProfileUpdate(BaseSchema):
    """Schema for updating user profile."""

    current_level: str | None = Field(None, pattern=r"^(A1|A2|B1|B2|C1|C2)$")
    target_level: str | None = Field(None, pattern=r"^(A1|A2|B1|B2|C1|C2)$")
    target_exam: str | None = Field(None, max_length=50)
    weak_areas: list[str] | None = None
    learning_preferences: dict[str, Any] | None = None
    daily_goal_minutes: int | None = Field(None, ge=5, le=480)
    timezone: str | None = Field(None, max_length=50)


class UserProfileResponse(UUIDSchema):
    """User profile response."""

    user_id: UUID
    current_level: str
    target_level: str | None
    target_exam: str | None
    weak_areas: list[str]
    learning_preferences: dict[str, Any]
    daily_goal_minutes: int
    timezone: str
    updated_at: datetime


class UserProgressResponse(UUIDSchema):
    """User progress per skill."""

    user_id: UUID
    skill: str
    level: str
    accuracy: float
    total_exercises: int
    correct_answers: int
    streak_days: int
    last_practice: datetime | None
    detailed_metrics: dict[str, Any]


class TokenResponse(BaseSchema):
    """Authentication token response."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
