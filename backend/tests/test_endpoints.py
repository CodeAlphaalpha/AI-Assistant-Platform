"""Tests for API endpoints."""

import pytest
from httpx import AsyncClient
from app.main import app


@pytest.mark.asyncio
async def test_health_check():
    """Test health endpoint."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "checks" in data


@pytest.mark.asyncio
async def test_root():
    """Test root endpoint."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["service"] == "LinguaAI"


@pytest.mark.asyncio
async def test_languages_endpoint():
    """Test languages list endpoint."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/api/v1/translate/languages")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 50


@pytest.mark.asyncio
async def test_register_user():
    """Test user registration."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "email": "test@example.com",
                "password": "Test@123!",
                "full_name": "Test User",
            },
        )
        # May fail if user exists, that's ok
        assert response.status_code in [201, 409]


@pytest.mark.asyncio
async def test_translation_unauthorized():
    """Test translation endpoint requires auth."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/api/v1/translate/",
            json={
                "text": "Hello",
                "target_language": "es",
            },
        )
        assert response.status_code == 401


@pytest.mark.asyncio
async def test_analytics_unauthorized():
    """Test analytics endpoint requires auth."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/api/v1/analytics/dashboard")
        assert response.status_code == 401
