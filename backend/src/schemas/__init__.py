"""Pydantic schemas for API request/response validation."""

from src.schemas.user import (
    UserCreate,
    UserLogin,
    UserResponse,
    UserProfileResponse,
    UserProfileUpdate,
    UserProgressResponse,
    TokenResponse,
)
from src.schemas.learning import (
    SessionCreate,
    SessionResponse,
    SessionSummaryResponse,
    InteractionRequest,
    InteractionResponse,
    ExerciseResponse,
)
from src.schemas.vocabulary import (
    VocabularyCardCreate,
    VocabularyCardResponse,
    CardReviewRequest,
    CardReviewResponse,
)
from src.schemas.common import (
    PaginatedResponse,
    HealthResponse,
    ErrorResponse,
)

__all__ = [
    # User
    "UserCreate",
    "UserLogin",
    "UserResponse",
    "UserProfileResponse",
    "UserProfileUpdate",
    "UserProgressResponse",
    "TokenResponse",
    # Learning
    "SessionCreate",
    "SessionResponse",
    "SessionSummaryResponse",
    "InteractionRequest",
    "InteractionResponse",
    "ExerciseResponse",
    # Vocabulary
    "VocabularyCardCreate",
    "VocabularyCardResponse",
    "CardReviewRequest",
    "CardReviewResponse",
    # Common
    "PaginatedResponse",
    "HealthResponse",
    "ErrorResponse",
]
