"""Tests for health check endpoints."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_endpoint(client: AsyncClient):
    """Health endpoint should return healthy status."""
    response = await client.get("/health")
    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data
    assert "environment" in data


@pytest.mark.asyncio
async def test_readiness_endpoint(client: AsyncClient):
    """Readiness endpoint should return status with checks."""
    response = await client.get("/ready")
    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "healthy"
    assert "checks" in data
