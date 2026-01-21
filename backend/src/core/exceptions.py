"""Application exceptions with standardized error codes.

All custom exceptions inherit from AppException which provides
consistent error response format across the API.
"""

from typing import Any


class AppException(Exception):
    """Base exception for application errors."""

    def __init__(
        self,
        message: str,
        code: str = "INTERNAL_ERROR",
        status_code: int = 500,
        details: dict[str, Any] | None = None,
    ) -> None:
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details or {}
        super().__init__(message)

    def to_dict(self) -> dict[str, Any]:
        """Convert exception to API response format."""
        return {
            "error": {
                "code": self.code,
                "message": self.message,
                "details": self.details,
            }
        }


class AuthenticationError(AppException):
    """Invalid or missing authentication."""

    def __init__(self, message: str = "Authentication required") -> None:
        super().__init__(message, "AUTHENTICATION_ERROR", 401)


class AuthorizationError(AppException):
    """Insufficient permissions for the requested resource."""

    def __init__(self, message: str = "Permission denied") -> None:
        super().__init__(message, "AUTHORIZATION_ERROR", 403)


class NotFoundError(AppException):
    """Requested resource does not exist."""

    def __init__(self, resource: str, identifier: str | None = None) -> None:
        message = f"{resource} not found"
        if identifier:
            message = f"{resource} '{identifier}' not found"
        super().__init__(message, "NOT_FOUND", 404, {"resource": resource})


class ValidationError(AppException):
    """Request validation failed."""

    def __init__(self, message: str, errors: list[dict[str, Any]] | None = None) -> None:
        super().__init__(message, "VALIDATION_ERROR", 422, {"errors": errors or []})


class ConflictError(AppException):
    """Resource conflict (e.g., duplicate entry)."""

    def __init__(self, message: str, field: str | None = None) -> None:
        details = {"field": field} if field else {}
        super().__init__(message, "CONFLICT", 409, details)


class RateLimitError(AppException):
    """Request rate limit exceeded."""

    def __init__(self, retry_after: int = 60) -> None:
        super().__init__(
            f"Rate limit exceeded. Retry after {retry_after} seconds",
            "RATE_LIMIT_EXCEEDED",
            429,
            {"retry_after": retry_after},
        )


class ExternalServiceError(AppException):
    """External service (LLM, Speech API) failure."""

    def __init__(self, service: str, message: str) -> None:
        super().__init__(
            f"{service} service error: {message}",
            "EXTERNAL_SERVICE_ERROR",
            503,
            {"service": service},
        )


class SessionError(AppException):
    """Learning session related error."""

    def __init__(self, message: str, session_id: str | None = None) -> None:
        details = {"session_id": session_id} if session_id else {}
        super().__init__(message, "SESSION_ERROR", 400, details)
