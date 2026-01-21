"""Learning session management endpoints with SSE streaming."""

from collections.abc import AsyncGenerator
from datetime import datetime
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Query
from sqlalchemy import select
from sse_starlette.sse import EventSourceResponse

from src.api.deps import CurrentUser, DBSession
from src.core.exceptions import NotFoundError, SessionError
from src.core.logging import get_logger
from src.core.telemetry import LearningSessionTracer
from src.models.learning import LearningSession, SessionStatus, SessionSummary
from src.schemas.learning import (
    InteractionRequest,
    InteractionResponse,
    SessionCreate,
    SessionResponse,
    SessionSummaryResponse,
)

router = APIRouter()
logger = get_logger(__name__)


@router.post("", response_model=SessionResponse, status_code=201)
async def create_session(
    data: SessionCreate,
    current_user: CurrentUser,
    db: DBSession,
) -> SessionResponse:
    """Start a new learning session.

    Creates session record and initializes tracking.
    Returns session details including trace ID for debugging.
    """
    session = LearningSession(
        user_id=current_user.id,
        session_type=data.session_type,
        module=data.module,
        skill=data.skill,
        level=data.level or current_user.profile.current_level,
    )
    db.add(session)
    await db.flush()

    logger.info(
        "Session started",
        session_id=str(session.id),
        user_id=str(current_user.id),
        module=data.module,
    )

    return SessionResponse.model_validate(session)


@router.get("", response_model=list[SessionResponse])
async def list_sessions(
    current_user: CurrentUser,
    db: DBSession,
    limit: int = Query(default=20, le=100),
    offset: int = Query(default=0, ge=0),
) -> list[SessionResponse]:
    """List user's learning sessions with pagination."""
    result = await db.execute(
        select(LearningSession)
        .where(LearningSession.user_id == current_user.id)
        .order_by(LearningSession.started_at.desc())
        .limit(limit)
        .offset(offset)
    )
    sessions = result.scalars().all()
    return [SessionResponse.model_validate(s) for s in sessions]


@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(
    session_id: UUID,
    current_user: CurrentUser,
    db: DBSession,
) -> SessionResponse:
    """Get details of a specific session."""
    session = await _get_user_session(db, session_id, current_user.id)
    return SessionResponse.model_validate(session)


@router.post("/{session_id}/interact")
async def interact(
    session_id: UUID,
    interaction: InteractionRequest,
    current_user: CurrentUser,
    db: DBSession,
) -> EventSourceResponse:
    """Submit an interaction and receive streaming response.

    Uses Server-Sent Events for real-time feedback delivery.
    Supports answer submissions, hint requests, and questions.
    """
    session = await _get_user_session(db, session_id, current_user.id)

    if session.status != SessionStatus.ACTIVE.value:
        raise SessionError("Session is not active", str(session_id))

    async def event_generator() -> AsyncGenerator[dict[str, Any], None]:
        with LearningSessionTracer.trace_interaction(
            interaction.interaction_type,
            str(interaction.exercise_id) if interaction.exercise_id else None,
        ):
            # TODO: Process through agent system
            # For now, return a placeholder response
            yield {
                "event": "feedback",
                "data": {
                    "type": "text",
                    "content": "Processing your response...",
                },
            }

            yield {
                "event": "complete",
                "data": {
                    "is_correct": True,
                    "score": 0.85,
                    "feedback": "Good answer!",
                },
            }

    return EventSourceResponse(event_generator())


@router.post("/{session_id}/end", response_model=SessionSummaryResponse)
async def end_session(
    session_id: UUID,
    current_user: CurrentUser,
    db: DBSession,
) -> SessionSummaryResponse:
    """End a learning session and get summary.

    Calculates final scores, generates recommendations,
    and awards XP based on performance.
    """
    session = await _get_user_session(db, session_id, current_user.id)

    if session.status != SessionStatus.ACTIVE.value:
        raise SessionError("Session already ended", str(session_id))

    # Update session status
    session.status = SessionStatus.COMPLETED.value
    session.ended_at = datetime.utcnow()
    session.duration_seconds = int(
        (session.ended_at - session.started_at).total_seconds()
    )

    # Create session summary
    summary = SessionSummary(
        session_id=session.id,
        overall_score=0.85,  # TODO: Calculate from interactions
        skill_scores={},
        mistakes_summary=[],
        recommendations=["Continue practicing vocabulary"],
        xp_earned=50,
    )
    db.add(summary)
    await db.flush()

    logger.info(
        "Session completed",
        session_id=str(session_id),
        duration=session.duration_seconds,
        score=summary.overall_score,
    )

    return SessionSummaryResponse.model_validate(summary)


async def _get_user_session(
    db: DBSession,
    session_id: UUID,
    user_id: UUID,
) -> LearningSession:
    """Get session belonging to user or raise NotFoundError."""
    result = await db.execute(
        select(LearningSession)
        .where(LearningSession.id == session_id)
        .where(LearningSession.user_id == user_id)
    )
    session = result.scalar_one_or_none()
    if not session:
        raise NotFoundError("Session", str(session_id))
    return session
