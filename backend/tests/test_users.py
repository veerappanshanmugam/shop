"""Tests for user API endpoints."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_user_success(client: AsyncClient):
    """Test creating a new user with valid data."""
    resp = await client.post(
        "/users",
        json={"email": "alice@example.com", "name": "Alice"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["email"] == "alice@example.com"
    assert data["name"] == "Alice"
    assert "id" in data
    assert data["id"] is not None


@pytest.mark.asyncio
async def test_create_user_duplicate_email(client: AsyncClient):
    """Test that creating a user with a duplicate email is rejected."""
    user_data = {"email": "bob@example.com", "name": "Bob"}
    resp1 = await client.post("/users", json=user_data)
    assert resp1.status_code == 200

    resp2 = await client.post("/users", json=user_data)
    assert resp2.status_code == 400
    assert "already registered" in resp2.json()["detail"].lower()


@pytest.mark.asyncio
async def test_get_user_by_id(client: AsyncClient):
    """Test retrieving a user by ID."""
    create_resp = await client.post(
        "/users",
        json={"email": "charlie@example.com", "name": "Charlie"},
    )
    user_id = create_resp.json()["id"]

    get_resp = await client.get(f"/users/{user_id}")
    assert get_resp.status_code == 200
    data = get_resp.json()
    assert data["id"] == user_id
    assert data["email"] == "charlie@example.com"
    assert data["name"] == "Charlie"


@pytest.mark.asyncio
async def test_get_user_not_found(client: AsyncClient):
    """Test that requesting a non-existent user returns 404."""
    resp = await client.get("/users/9999")
    assert resp.status_code == 404
    assert "not found" in resp.json()["detail"].lower()


@pytest.mark.asyncio
async def test_list_users(client: AsyncClient):
    """Test listing all users."""
    # Initially empty
    resp = await client.get("/users")
    assert resp.status_code == 200
    assert resp.json() == []

    # Create two users
    await client.post("/users", json={"email": "user1@example.com", "name": "User One"})
    await client.post("/users", json={"email": "user2@example.com", "name": "User Two"})

    resp = await client.get("/users")
    assert resp.status_code == 200
    users = resp.json()
    assert len(users) == 2
    emails = {u["email"] for u in users}
    assert emails == {"user1@example.com", "user2@example.com"}
