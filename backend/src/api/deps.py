"""FastAPI dependencies for authentication and database access."""

from typing import Annotated
from uuid import UUID

from fastapi import Depends, Header
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.exceptions import AuthenticationError
from src.models.database import get_db
from src.models.user import User
from src.services.auth import AuthService
from src.services.user import UserService

DBSession = Annotated[AsyncSession, Depends(get_db)]


async def get_current_user(
    db: DBSession,
    authorization: Annotated[str | None, Header()] = None,
) -> User:
    """Dependency to get the current authenticated user.

    Args:
        db: Database session.
        authorization: Bearer token from Authorization header.

    Returns:
        Authenticated User model instance.

    Raises:
        AuthenticationError: If token is missing or invalid.
    """
    if not authorization:
        raise AuthenticationError("Missing authorization header")

    # Extract token from "Bearer <token>" format
    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise AuthenticationError("Invalid authorization format")

    token = parts[1]
    payload = AuthService.decode_token(token)

    user_id = payload.get("sub")
    if not user_id:
        raise AuthenticationError("Invalid token payload")

    user_service = UserService(db)
    return await user_service.get_by_id(UUID(user_id))


CurrentUser = Annotated[User, Depends(get_current_user)]


async def get_optional_user(
    db: DBSession,
    authorization: Annotated[str | None, Header()] = None,
) -> User | None:
    """Dependency for optionally authenticated endpoints."""
    if not authorization:
        return None

    try:
        return await get_current_user(db, authorization)
    except AuthenticationError:
        return None


OptionalUser = Annotated[User | None, Depends(get_optional_user)]
