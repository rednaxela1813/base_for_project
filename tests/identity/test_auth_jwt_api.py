# tests/identity/test_auth_jwt_api.py

import pytest
from django.contrib.auth import get_user_model

from config.identity import services as identity_services
from config.identity.models import Organization, OrganizationMember

User = get_user_model()


@pytest.mark.django_db
def test_register_creates_user_and_org(client):
    """
    POST /api/v1/auth/register/:
    - создаёт пользователя;
    - при наличии org_name создаёт организацию и membership с ролью owner;
    - возвращает user + organization.
    """
    payload = {
        "email": "newuser@example.com",
        "password": "secret123",
        "org_name": "My First Business",
    }

    resp = client.post(
        "/api/v1/auth/register/",
        data=payload,
        content_type="application/json",
    )

    assert resp.status_code == 201
    data = resp.json()

    # user-часть ответа
    user_data = data["user"]
    assert user_data["email"] == "newuser@example.com"
    assert "id" in user_data

    user = User.objects.get(email="newuser@example.com")
    # пароль должен быть захэширован
    assert user.check_password("secret123")

    # organization-часть ответа
    org_data = data["organization"]
    assert org_data["name"] == "My First Business"
    assert "public_id" in org_data

    org = Organization.objects.get(name="My First Business")
    # проверяем membership owner
    membership = OrganizationMember.objects.get(org=org, user=user)
    assert membership.role == "owner"


@pytest.mark.django_db
def test_register_without_org_name_creates_user_only(client):
    """
    Если org_name не передан, создаём только пользователя,
    organization в ответе должен быть null.
    """
    payload = {
        "email": "solo@example.com",
        "password": "secret123",
    }

    resp = client.post(
        "/api/v1/auth/register/",
        data=payload,
        content_type="application/json",
    )

    assert resp.status_code == 201
    data = resp.json()

    user_data = data["user"]
    assert user_data["email"] == "solo@example.com"

    # organization отсутствует или равен null
    assert data["organization"] is None

    # в БД нет организаций, связанных с этим пользователем
    user = User.objects.get(email="solo@example.com")
    assert not OrganizationMember.objects.filter(user=user).exists()


@pytest.mark.django_db
def test_login_returns_access_and_refresh_tokens(client):
    """
    POST /api/v1/auth/login/:
    - при корректных кредах возвращает access и refresh токены.
    """
    User.objects.create_user(
        email="user@example.com",
        password="secret123",
    )

    payload = {
        "email": "user@example.com",
        "password": "secret123",
    }

    resp = client.post(
        "/api/v1/auth/login/",
        data=payload,
        content_type="application/json",
    )

    assert resp.status_code == 200
    data = resp.json()
    assert "access" in data
    assert "refresh" in data
    assert isinstance(data["access"], str)
    assert isinstance(data["refresh"], str)


@pytest.mark.django_db
def test_login_invalid_credentials_returns_401(client):
    """
    При неверном пароле login должен вернуть 401.
    Формат тела пока не фиксируем жёстко, важно, что нет токенов.
    """
    User.objects.create_user(
        email="user@example.com",
        password="secret123",
    )

    payload = {
        "email": "user@example.com",
        "password": "wrongpass",
    }

    resp = client.post(
        "/api/v1/auth/login/",
        data=payload,
        content_type="application/json",
    )

    assert resp.status_code == 401
    data = resp.json()
    assert "access" not in data
    assert "refresh" not in data


@pytest.mark.django_db
def test_logout_blacklists_refresh_token(client):
    """
    POST /api/v1/auth/logout/:
    - принимает refresh,
    - чёрный список реализует SimpleJWT (мы доверяем его логике),
    - достаточно проверить, что endpoint возвращает 200/205/204 на валидный refresh.
    """
    User.objects.create_user(
        email="user@example.com",
        password="secret123",
    )

    # логинимся и получаем refresh
    login_resp = client.post(
        "/api/v1/auth/login/",
        data={"email": "user@example.com", "password": "secret123"},
        content_type="application/json",
    )
    assert login_resp.status_code == 200
    tokens = login_resp.json()
    refresh = tokens["refresh"]

    # отправляем refresh в logout
    logout_resp = client.post(
        "/api/v1/auth/logout/",
        data={"refresh": refresh},
        content_type="application/json",
    )

    assert logout_resp.status_code in (200, 204, 205)
