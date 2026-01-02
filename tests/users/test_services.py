# tests/users/test_services.py

import pytest
from django.contrib.auth import get_user_model

from config.users import services, exceptions, signals
# ^^^ тут поставь реальный python-путь до твоего приложения,
# например: from core.apps.users import services, exceptions, signals

User = get_user_model()


@pytest.mark.django_db
def test_activate_deactivate_user():
    """
    Сервисы должны корректно активировать/деактивировать пользователя
    и посылать соответствующие события.
    """
    user = User.objects.create_user(email="user@example.com", password="secret123")
    assert user.is_active is True

    # --- Проверяем user_deactivated -----------------------------------------
    deactivated_state = {"called": False, "user": None}

    def deactivated_handler(sender, user, **kwargs):
        deactivated_state["called"] = True
        deactivated_state["user"] = user

    signals.user_deactivated.connect(deactivated_handler, weak=False)

    services.deactivate_user(user)

    user.refresh_from_db()
    assert user.is_active is False
    assert deactivated_state["called"] is True
    assert deactivated_state["user"].id == user.id

    signals.user_deactivated.disconnect(deactivated_handler)

    # --- Проверяем user_activated -------------------------------------------
    activated_state = {"called": False, "user": None}

    def activated_handler(sender, user, **kwargs):
        activated_state["called"] = True
        activated_state["user"] = user

    signals.user_activated.connect(activated_handler, weak=False)

    services.activate_user(user)

    user.refresh_from_db()
    assert user.is_active is True
    assert activated_state["called"] is True
    assert activated_state["user"].id == user.id

    signals.user_activated.disconnect(activated_handler)


@pytest.mark.django_db
def test_cannot_deactivate_superuser_self():
    """
    Нельзя деактивировать самого себя, если ты superuser.
    Это защита от самоблокировки критичных аккаунтов.
    """
    admin = User.objects.create_superuser(
        email="admin@example.com",
        password="adminpass",
    )

    with pytest.raises(exceptions.UserOperationNotAllowedError) as exc_info:
        services.deactivate_user(admin, acting_user=admin)

    assert exc_info.value.code == "USER_OPERATION_NOT_ALLOWED"


@pytest.mark.django_db
def test_set_temporary_password_sets_flag_and_emits_event():
    """
    Временный пароль должен устанавливаться и событие user_password_changed
    должно отправляться.
    """
    user = User.objects.create_user(email="user@example.com", password="oldpass")

    password_changed_state = {"called": False, "user": None}

    def password_changed_handler(sender, user, **kwargs):
        password_changed_state["called"] = True
        password_changed_state["user"] = user

    signals.user_password_changed.connect(password_changed_handler, weak=False)

    temp_password = services.set_temporary_password(user)

    user.refresh_from_db()
    assert user.check_password(temp_password)
    assert user.must_change_password is True

    assert password_changed_state["called"] is True
    assert password_changed_state["user"].id == user.id

    signals.user_password_changed.disconnect(password_changed_handler)


@pytest.mark.django_db
def test_get_user_by_public_id_returns_user():
    user = User.objects.create_user(email="user@example.com", password="secret123")

    found = services.get_user_by_public_id(user.public_id)
    assert found.id == user.id


@pytest.mark.django_db
def test_get_user_by_public_id_raises_if_not_found():
    import uuid

    random_uuid = uuid.uuid4()

    with pytest.raises(exceptions.UserNotFoundError):
        services.get_user_by_public_id(random_uuid)


@pytest.mark.django_db
def test_get_user_by_email_returns_user():
    user = User.objects.create_user(email="user@example.com", password="secret123")

    found = services.get_user_by_email("user@example.com")
    assert found.id == user.id


@pytest.mark.django_db
def test_get_user_by_email_raises_if_not_found():
    with pytest.raises(exceptions.UserNotFoundError):
        services.get_user_by_email("missing@example.com")
