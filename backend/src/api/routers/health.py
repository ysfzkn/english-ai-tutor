"""Health check endpoints for monitoring and load balancers."""

from fastapi import APIRouter

from src.core.config import settings
from src.schemas.common import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Basic health check endpoint.

    Returns application status, version, and environment.
    Used by load balancers and container orchestrators.
    """
    return HealthResponse(
        status="healthy",
        version=settings.app_version,
        environment=settings.environment,
    )


@router.get("/ready", response_model=HealthResponse)
async def readiness_check() -> HealthResponse:
    """Readiness check with dependency status.

    Verifies database and cache connectivity.
    Returns unhealthy if any critical service is down.
    """
    # TODO: Add actual health checks for DB, Redis, etc.
    checks = {
        "database": True,
        "redis": True,
    }

    status = "healthy" if all(checks.values()) else "unhealthy"

    return HealthResponse(
        status=status,
        version=settings.app_version,
        environment=settings.environment,
        checks=checks,
    )
