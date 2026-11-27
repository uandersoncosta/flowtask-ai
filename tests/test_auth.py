from httpx import AsyncClient

from app.models.user import User


async def test_register_success(async_client: AsyncClient) -> None:
    response = await async_client.post(
        "/v1/auth/register",
        json={
            "email": "newuser@example.com",
            "full_name": "New User",
            "password": "password123",
        },
    )

    assert response.status_code == 201

    data = response.json()
    assert data["email"] == "newuser@example.com"
    assert data["full_name"] == "New User"
    assert "id" in data
    assert "created_at" in data
    assert "hashed_password" not in data


async def test_register_duplicated_email(async_client: AsyncClient) -> None:
    payload = {
        "email": "duplicate@example.com",
        "full_name": "Duplicate User",
        "password": "password123",
    }

    first_response = await async_client.post(
        "/v1/auth/register",
        json=payload,
    )
    second_response = await async_client.post(
        "/v1/auth/register",
        json=payload,
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409


async def test_login_success(async_client: AsyncClient, user: User) -> None:
    response = await async_client.post(
        "/v1/auth/login",
        data={
            "username": user.email,
            "password": "password123",
        },
    )

    assert response.status_code == 200

    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["access_token"]


async def test_login_invalid_credentials(async_client: AsyncClient, user: User) -> None:
    response = await async_client.post(
        "/v1/auth/login",
        data={
            "username": user.email,
            "password": "wrongpassword",
        },
    )

    assert response.status_code == 401


async def test_protected_route_without_token(async_client: AsyncClient) -> None:
    response = await async_client.get("/v1/auth/me")

    assert response.status_code == 401
