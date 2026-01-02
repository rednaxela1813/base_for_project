# tests/identity/test_auth_api.py

import pytest
from django.contrib.auth import get_user_model

from config.identity import services as identity_services
from config.identity.models import OrganizationMember

User = get_user_model()


@pytest.mark.django_db
def test_me_returns_basic_user_info_and_orgs(client):
    """
    GET /api/v1/auth/me/ возвращает:
    - базовую информацию о пользователе,
    - список организаций, в которых он состоит, с ролями.
    """
    user = User.objects.create_user(
        email="user@example.com",
        password="userpass",
    )

    # создаём 2 организации и добавляем пользователя в одну как member,
    # а во вторую как admin
    org_owner = User.objects.create_user(
        email="owner@example.com",
        password="ownerpass",
    )

    org1 = identity_services.create_organization(
        name="Org One",
        owner=org_owner,
    )
    org2 = identity_services.create_organization(
        name="Org Two",
        owner=org_owner,
    )

    identity_services.add_member(org=org1, user=user, role="member")
    identity_services.add_member(org=org2, user=user, role="admin")

    client.force_login(user)

    resp = client.get("/api/v1/auth/me/")
    assert resp.status_code == 200

    data = resp.json()

    # базовая информация о пользователе
    assert data["email"] == "user@example.com"
    # можно проверять id, но главное — что поле есть
    assert "id" in data

    # организации
    orgs = data["organizations"]
    # пользователь состоит в двух организациях
    assert len(orgs) == 2

    # приводим к более удобному виду для проверок
    by_name = {item["name"]: item for item in orgs}

    assert by_name["Org One"]["role"] == "member"
    assert by_name["Org Two"]["role"] == "admin"

    # у организаций должен быть public_id
    assert "public_id" in by_name["Org One"]
    assert "public_id" in by_name["Org Two"]


@pytest.mark.django_db
def test_me_returns_empty_orgs_if_no_memberships(client):
    """
    Если пользователь не состоит ни в одной организации,
    organizations должен быть пустым списком.
    """
    user = User.objects.create_user(
        email="lonely@example.com",
        password="userpass",
    )

    client.force_login(user)

    resp = client.get("/api/v1/auth/me/")
    assert resp.status_code == 200

    data = resp.json()
    assert data["email"] == "lonely@example.com"
    assert data["organizations"] == []


@pytest.mark.django_db
def test_me_requires_authenticated_user(client):
    """
    Неавторизованный пользователь должен получать 401.
    Формат тела можем пока не фиксировать жёстко, достаточно статуса.
    """
    resp = client.get("/api/v1/auth/me/")
    assert resp.status_code in (401, 403)
