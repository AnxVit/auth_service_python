import pytest

@pytest.mark.asyncio
async def test_register(client):
    response = await client.post("/auth/register", json={
        "email": "test@test.com",
        "password": "12345678"
    })

    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@test.com"

@pytest.mark.asyncio
async def test_register_user_already_exist(client):
    response = await client.post("/auth/register", json={
        "email": "test@test.com",
        "password": "12345678"
    })

    response = await client.post("/auth/register", json={
        "email": "test@test.com",
        "password": "123456789"
    })

    assert response.status_code == 409

@pytest.mark.asyncio
async def test_login(client):
    await client.post(
        "/auth/register",
        json={"email": "test@test.com", "password": "12345678"}
    )

    response = await client.post(
        "/auth/login",
        data={
            "username": "test@test.com",
            "password": "12345678"
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )

    assert response.status_code == 200
    assert "access_token" in response.json()

@pytest.mark.asyncio
async def test_login_wrong_password(client):
    response = await client.post(
            "/auth/register",
            json={"email": "test@test.com", "password": "12345678"}
        )

    response = await client.post(
        "/auth/login",
        data={
            "username": "test@test.com",
            "password": "wrong"
        },
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_login_unknown_user(client):
    response = await client.post(
        "/auth/login",
        data={
            "username": "unknow@test.com",
            "password": "12345678"
        },
    )

    assert response.status_code == 404