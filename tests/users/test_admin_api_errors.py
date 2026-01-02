# tests/users/test_admin_api_errors.py

import uuid

import pytest
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.mark.django_db
def test_patch_self_deactivate_returns_domain_error_format(client):
    """
    Если суперюзер пытается деактивировать сам себя через admin-API,
    сервис бросает UserOperationNotAllowedError, а API возвращает
    единый формат ошибки:

    {
      "error": {
        "code": "USER_OPERATION_NOT_ALLOWED",
        "message": "..."
      }
    }

    со статусом 403.
    """
    admin = User.objects.create_superuser(
        email="admin@example.com",
        password="adminpass",
    )

    client.force_login(admin)

    resp = client.patch(
        f"/api/v1/users/{admin.public_id}/",
        data={"is_active": False},
        content_type="application/json",
    )

    assert resp.status_code == 403
    data = resp.json()

    assert "error" in data
    assert data["error"]["code"] == "USER_OPERATION_NOT_ALLOWED"
    assert isinstance(data["error"]["message"], str)
    assert data["error"]["message"]


@pytest.mark.django_db
def test_user_detail_not_found_returns_domain_error_format(client):
    """
    Если запрашиваем детальную инфу по несуществующему public_id,
    сервис бросает UserNotFoundError, а API возвращает:

    {
      "error": {
        "code": "USER_NOT_FOUND",
        "message": "User not found"
      }
    }

    со статусом 404.
    """
    admin = User.objects.create_superuser(
        email="admin@example.com",
        password="adminpass",
    )
    client.force_login(admin)

    random_id = uuid.uuid4()

    resp = client.get(f"/api/v1/users/{random_id}/")
    assert resp.status_code == 404

    data = resp.json()
    assert "error" in data
    assert data["error"]["code"] == "USER_NOT_FOUND"
    assert isinstance(data["error"]["message"], str)
    assert data["error"]["message"]
