# tests/users/test_admin_api.py

import pytest
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.mark.django_db
def test_staff_can_list_users(client):
    """
    staff-пользователь должен иметь доступ к списку пользователей.
    """
    # создаём staff-пользователя, через которого будем ходить в API
    admin = User.objects.create_user(
        email="admin@example.com",
        password="adminpass",
        is_staff=True,
    )

    # создаём несколько пользователей в списке
    User.objects.create_user(email="u1@example.com", password="pass12345")
    User.objects.create_user(email="u2@example.com", password="pass12345", is_active=False)

    client.force_login(admin)

    resp = client.get("/api/v1/users/")
    assert resp.status_code == 200

    data = resp.json()
    # ожидаем список (DRF возвращает list в простом ListAPIView)
    assert isinstance(data, list)
    assert len(data) == 3  # admin + 2 обычных пользователей

    # проверим, что в ответе есть необходимые поля
    item = data[0]
    assert "public_id" in item
    assert "email" in item
    assert "is_active" in item


@pytest.mark.django_db
def test_non_staff_cannot_list_users(client):
    """
    Обычный пользователь (не staff) не должен иметь доступа к списку пользователей.
    """
    user = User.objects.create_user(
        email="user@example.com",
        password="userpass",
        is_staff=False,
    )

    client.force_login(user)

    resp = client.get("/api/v1/users/")
    # 403 Forbidden
    assert resp.status_code == 403


@pytest.mark.django_db
def test_filter_users_by_email(client):
    """
    Должна быть возможность фильтровать список по email (по подстроке).
    """
    admin = User.objects.create_user(
        email="admin@example.com",
        password="adminpass",
        is_staff=True,
    )

    User.objects.create_user(email="alice@example.com", password="pass12345")
    User.objects.create_user(email="bob@example.com", password="pass12345")
    User.objects.create_user(email="charlie@another.com", password="pass12345")

    client.force_login(admin)

    # ищем всех, где email содержит "example.com"
    resp = client.get("/api/v1/users/", {"email": "example.com"})
    assert resp.status_code == 200

    data = resp.json()
    # alice, bob, admin → три записи с example.com (если у admin такой же домен)
    emails = {item["email"] for item in data}
    assert "alice@example.com" in emails
    assert "bob@example.com" in emails


@pytest.mark.django_db
def test_filter_users_by_is_active(client):
    """
    Должна быть возможность фильтровать по is_active.
    """
    admin = User.objects.create_user(
        email="admin@example.com",
        password="adminpass",
        is_staff=True,
    )

    User.objects.create_user(email="active1@example.com", password="pass12345", is_active=True)
    User.objects.create_user(email="inactive1@example.com", password="pass12345", is_active=False)

    client.force_login(admin)

    # Только активные
    resp = client.get("/api/v1/users/", {"is_active": "true"})
    assert resp.status_code == 200
    data = resp.json()
    assert all(item["is_active"] is True for item in data)

    # Только неактивные
    resp = client.get("/api/v1/users/", {"is_active": "false"})
    assert resp.status_code == 200
    data = resp.json()
    assert all(item["is_active"] is False for item in data)






@pytest.mark.django_db
def test_staff_can_retrieve_user_detail(client):
    """
    staff-пользователь может получить детальную информацию по public_id.
    """
    admin = User.objects.create_user(
        email="admin@example.com",
        password="adminpass",
        is_staff=True,
    )
    user = User.objects.create_user(
        email="user@example.com",
        password="userpass",
        first_name="Alice",
        last_name="Example",
    )

    client.force_login(admin)

    resp = client.get(f"/api/v1/users/{user.public_id}/")
    assert resp.status_code == 200

    data = resp.json()
    assert data["public_id"] == str(user.public_id)
    assert data["email"] == "user@example.com"
    assert data["first_name"] == "Alice"
    assert data["last_name"] == "Example"


@pytest.mark.django_db
def test_non_staff_cannot_retrieve_user_detail(client):
    """
    Обычный пользователь не должен иметь доступ к детальному admin-API.
    """
    user = User.objects.create_user(
        email="user@example.com",
        password="userpass",
        is_staff=False,
    )
    other = User.objects.create_user(
        email="other@example.com",
        password="otherpass",
    )

    client.force_login(user)

    resp = client.get(f"/api/v1/users/{other.public_id}/")
    assert resp.status_code == 403


@pytest.mark.django_db
def test_staff_can_deactivate_and_activate_user_via_patch(client):
    """
    PATCH /api/v1/users/{public_id}/ должен уметь:
    - деактивировать пользователя (is_active=False) через доменный сервис,
    - активировать обратно (is_active=True).
    При этом должны срабатывать соответствующие сигналы.
    """
    from config.users import signals  # замени на реальный путь до приложения

    admin = User.objects.create_user(
        email="admin@example.com",
        password="adminpass",
        is_staff=True,
    )
    user = User.objects.create_user(
        email="user@example.com",
        password="userpass",
        is_active=True,
    )

    client.force_login(admin)

    # --- отлавливаем user_deactivated --------------------------------------
    deactivated_state = {"called": False, "user": None}

    def deactivated_handler(sender, user, **kwargs):
        deactivated_state["called"] = True
        deactivated_state["user"] = user

    signals.user_deactivated.connect(deactivated_handler, weak=False)

    resp = client.patch(
        f"/api/v1/users/{user.public_id}/",
        data={"is_active": False},
        content_type="application/json",
    )
    assert resp.status_code == 200

    user.refresh_from_db()
    assert user.is_active is False
    assert deactivated_state["called"] is True
    assert deactivated_state["user"].id == user.id

    signals.user_deactivated.disconnect(deactivated_handler)

    # --- отлавливаем user_activated ----------------------------------------
    activated_state = {"called": False, "user": None}

    def activated_handler(sender, user, **kwargs):
        activated_state["called"] = True
        activated_state["user"] = user

    signals.user_activated.connect(activated_handler, weak=False)

    resp = client.patch(
        f"/api/v1/users/{user.public_id}/",
        data={"is_active": True},
        content_type="application/json",
    )
    assert resp.status_code == 200

    user.refresh_from_db()
    assert user.is_active is True
    assert activated_state["called"] is True
    assert activated_state["user"].id == user.id

    signals.user_activated.disconnect(activated_handler)


@pytest.mark.django_db
def test_non_staff_cannot_patch_user(client):
    """
    Обычный пользователь не может менять флаги других пользователей через admin-API.
    """
    user = User.objects.create_user(
        email="user@example.com",
        password="userpass",
        is_staff=False,
    )
    other = User.objects.create_user(
        email="other@example.com",
        password="otherpass",
        is_active=True,
    )

    client.force_login(user)

    resp = client.patch(
        f"/api/v1/users/{other.public_id}/",
        data={"is_active": False},
        content_type="application/json",
    )
    assert resp.status_code == 403

    other.refresh_from_db()
    assert other.is_active is True





@pytest.mark.django_db
def test_patch_self_deactivate_returns_domain_error_format(client):
    """
    Если суперюзер пытается деактивировать сам себя через admin-API,
    сервис бросает UserOperationNotAllowedError, а API должен вернуть
    единый формат ошибки:
    {
      "error": {
        "code": "USER_OPERATION_NOT_ALLOWED",
        "message": "..."
      }
    }
    и корректный HTTP-статус (403).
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
    # сообщение можно просто проверить на непустоту
    assert isinstance(data["error"]["message"], str)
    assert data["error"]["message"]
