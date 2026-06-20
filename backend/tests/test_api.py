"""Tests for the authentication endpoints."""

import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.mark.anyio
async def test_root(client: AsyncClient):
    """Test that the root endpoint returns a healthy status."""
    response = await client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "LinguaAI"


@pytest.mark.anyio
async def test_register_missing_fields(client: AsyncClient):
    """Test registration fails with missing required fields."""
    response = await client.post("/api/v1/auth/register", json={})
    assert response.status_code == 422  # Validation error


@pytest.mark.anyio
async def test_register_weak_password(client: AsyncClient):
    """Test registration fails with a weak password."""
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "test@example.com",
            "password": "weak",  # Too short, no uppercase, no digit
        },
    )
    assert response.status_code == 422


@pytest.mark.anyio
async def test_login_wrong_credentials(client: AsyncClient):
    """Test login fails with wrong credentials."""
    response = await client.post(
        "/api/v1/auth/login/access-token",
        data={"username": "nobody@example.com", "password": "WrongPass1"},
    )
    assert response.status_code == 401


@pytest.mark.anyio
async def test_get_languages(client: AsyncClient):
    """Test the supported languages endpoint."""
    response = await client.get("/api/v1/translate/languages")
    assert response.status_code == 200
    languages = response.json()
    assert len(languages) > 30
    codes = [lang["code"] for lang in languages]
    assert "en" in codes
    assert "hi" in codes
    assert "es" in codes
