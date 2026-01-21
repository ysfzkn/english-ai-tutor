"""User management service."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.core.exceptions import ConflictError, NotFoundError
from src.models.user import User, UserProfile, UserProgress
from src.schemas.user import UserCreate, UserProfileUpdate
from src.services.auth import AuthService


class UserService:
    """Handles user registration, profile, and progress management."""

    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_by_id(self, user_id: UUID) -> User:
        """Get user by ID with profile loaded."""
        result = await self._db.execute(
            select(User)
            .options(selectinload(User.profile))
            .where(User.id == user_id)
        )
        user = result.scalar_one_or_none()
        if not user:
            raise NotFoundError("User", str(user_id))
        return user

    async def get_by_email(self, email: str) -> User | None:
        """Get user by email address."""
        result = await self._db.execute(
            select(User)
            .options(selectinload(User.profile))
            .where(User.email == email)
        )
        return result.scalar_one_or_none()

    async def create(self, data: UserCreate) -> User:
        """Create a new user with default profile."""
        # Check for existing user
        existing = await self.get_by_email(data.email)
        if existing:
            raise ConflictError("Email already registered", "email")

        # Create user
        user = User(
            email=data.email,
            name=data.name,
            password_hash=AuthService.hash_password(data.password),
            native_language=data.native_language,
        )
        self._db.add(user)
        await self._db.flush()

        # Create default profile
        profile = UserProfile(user_id=user.id)
        self._db.add(profile)

        # Initialize progress for all skills
        skills = ["speaking", "writing", "reading", "listening", "grammar", "vocabulary"]
        for skill in skills:
            progress = UserProgress(user_id=user.id, skill=skill)
            self._db.add(progress)

        await self._db.flush()
        return user

    async def update_profile(
        self,
        user_id: UUID,
        data: UserProfileUpdate,
    ) -> UserProfile:
        """Update user profile settings."""
        result = await self._db.execute(
            select(UserProfile).where(UserProfile.user_id == user_id)
        )
        profile = result.scalar_one_or_none()
        if not profile:
            raise NotFoundError("UserProfile", str(user_id))

        # Update only provided fields
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(profile, field, value)

        return profile

    async def get_progress(self, user_id: UUID) -> list[UserProgress]:
        """Get all skill progress for a user."""
        result = await self._db.execute(
            select(UserProgress).where(UserProgress.user_id == user_id)
        )
        return list(result.scalars().all())

    async def get_skill_progress(
        self,
        user_id: UUID,
        skill: str,
    ) -> UserProgress:
        """Get progress for a specific skill."""
        result = await self._db.execute(
            select(UserProgress)
            .where(UserProgress.user_id == user_id)
            .where(UserProgress.skill == skill)
        )
        progress = result.scalar_one_or_none()
        if not progress:
            raise NotFoundError("Progress", f"{user_id}/{skill}")
        return progress

    async def authenticate(self, email: str, password: str) -> User:
        """Authenticate user credentials."""
        user = await self.get_by_email(email)
        if not user or not AuthService.verify_password(password, user.password_hash):
            raise NotFoundError("User", email)
        return user
