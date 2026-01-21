"""User profile and progress management endpoints."""

from fastapi import APIRouter

from src.api.deps import CurrentUser, DBSession
from src.schemas.user import (
    UserProfileResponse,
    UserProfileUpdate,
    UserProgressResponse,
    UserResponse,
)
from src.services.user import UserService

router = APIRouter()


@router.get("/me", response_model=UserResponse)
async def get_current_user(current_user: CurrentUser) -> UserResponse:
    """Get current authenticated user details."""
    return UserResponse.model_validate(current_user)


@router.get("", response_model=UserProfileResponse)
async def get_profile(current_user: CurrentUser) -> UserProfileResponse:
    """Get current user's learning profile."""
    return UserProfileResponse.model_validate(current_user.profile)


@router.put("", response_model=UserProfileResponse)
async def update_profile(
    data: UserProfileUpdate,
    current_user: CurrentUser,
    db: DBSession,
) -> UserProfileResponse:
    """Update user learning profile settings.

    Accepts partial updates - only provided fields are changed.
    """
    user_service = UserService(db)
    profile = await user_service.update_profile(current_user.id, data)
    return UserProfileResponse.model_validate(profile)


@router.get("/progress", response_model=list[UserProgressResponse])
async def get_progress(
    current_user: CurrentUser,
    db: DBSession,
) -> list[UserProgressResponse]:
    """Get progress for all skills."""
    user_service = UserService(db)
    progress_list = await user_service.get_progress(current_user.id)
    return [UserProgressResponse.model_validate(p) for p in progress_list]


@router.get("/progress/{skill}", response_model=UserProgressResponse)
async def get_skill_progress(
    skill: str,
    current_user: CurrentUser,
    db: DBSession,
) -> UserProgressResponse:
    """Get progress for a specific skill.

    Valid skills: speaking, writing, reading, listening, grammar, vocabulary
    """
    user_service = UserService(db)
    progress = await user_service.get_skill_progress(current_user.id, skill)
    return UserProgressResponse.model_validate(progress)
