"""Authentication endpoints for registration and login."""

from fastapi import APIRouter

from src.api.deps import DBSession
from src.core.exceptions import AuthenticationError
from src.schemas.user import TokenResponse, UserCreate, UserLogin, UserResponse
from src.services.auth import AuthService
from src.services.user import UserService

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=201)
async def register(data: UserCreate, db: DBSession) -> UserResponse:
    """Register a new user account.

    Creates user with hashed password and default profile.
    Returns user data without sensitive information.
    """
    user_service = UserService(db)
    user = await user_service.create(data)
    return UserResponse.model_validate(user)


@router.post("/login", response_model=TokenResponse)
async def login(data: UserLogin, db: DBSession) -> TokenResponse:
    """Authenticate user and return JWT tokens.

    Returns access token for API requests and refresh token
    for obtaining new access tokens without re-authentication.
    """
    user_service = UserService(db)

    try:
        user = await user_service.authenticate(data.email, data.password)
    except Exception as e:
        raise AuthenticationError("Invalid email or password") from e

    tokens = AuthService.create_token_pair(str(user.id), user.email)
    return TokenResponse(**tokens)


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(refresh_token: str, db: DBSession) -> TokenResponse:
    """Get new access token using refresh token.

    Validates refresh token and issues new token pair.
    Original refresh token remains valid until expiration.
    """
    payload = AuthService.decode_token(refresh_token)

    if payload.get("type") != "refresh":
        raise AuthenticationError("Invalid refresh token")

    user_id = payload.get("sub")
    email = payload.get("email")

    if not user_id or not email:
        raise AuthenticationError("Invalid token payload")

    tokens = AuthService.create_token_pair(user_id, email)
    return TokenResponse(**tokens)
