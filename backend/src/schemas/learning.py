"""Learning session and exercise schemas."""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import Field

from src.schemas.common import BaseSchema, TimestampSchema, UUIDSchema


class SessionCreate(BaseSchema):
    """Schema for starting a new learning session."""

    session_type: str = Field(
        description="Type of session: lesson, practice, assessment, review"
    )
    module: str | None = Field(
        None,
        description="Learning module: technical, daily, yds, ielts",
    )
    skill: str | None = Field(
        None,
        description="Skill to practice: speaking, writing, reading, listening",
    )
    level: str | None = Field(
        None,
        pattern=r"^(A1|A2|B1|B2|C1|C2)$",
    )


class SessionResponse(UUIDSchema, TimestampSchema):
    """Learning session response."""

    user_id: UUID
    session_type: str
    module: str | None
    skill: str | None
    level: str | None
    started_at: datetime
    ended_at: datetime | None
    duration_seconds: int | None
    status: str


class SessionSummaryResponse(UUIDSchema):
    """Session summary with scores and recommendations."""

    session_id: UUID
    overall_score: float | None
    skill_scores: dict[str, float]
    mistakes_summary: list[dict[str, Any]]
    recommendations: list[str]
    xp_earned: int


class InteractionRequest(BaseSchema):
    """Schema for submitting an interaction in a session."""

    interaction_type: str = Field(
        description="Type: answer, question, hint_request, skip"
    )
    content: dict[str, Any] = Field(
        description="Interaction content (answer text, audio data, etc.)"
    )
    exercise_id: UUID | None = Field(
        None,
        description="Associated exercise ID if applicable",
    )
    time_spent_ms: int | None = Field(
        None,
        ge=0,
        description="Time spent on this interaction",
    )


class InteractionResponse(UUIDSchema):
    """Response to a learning interaction."""

    session_id: UUID
    exercise_id: UUID | None
    interaction_type: str
    is_correct: bool | None
    score: float | None
    feedback: dict[str, Any] | None
    next_exercise: "ExerciseResponse | None" = None


class ExerciseResponse(UUIDSchema, TimestampSchema):
    """Exercise content for practice."""

    type: str
    skill: str
    level: str
    topic: str | None
    content: dict[str, Any]
    hints: list[str]
    difficulty: int


class ExerciseGenerateRequest(BaseSchema):
    """Schema for generating new exercises."""

    type: str = Field(description="Exercise type")
    skill: str = Field(description="Target skill")
    level: str = Field(pattern=r"^(A1|A2|B1|B2|C1|C2)$")
    topic: str | None = None
    count: int = Field(default=5, ge=1, le=20)
    focus: str | None = Field(
        None,
        description="Focus area: grammar, vocabulary, pronunciation",
    )
