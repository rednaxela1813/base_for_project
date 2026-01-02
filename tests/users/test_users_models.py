# tests/users/test_models.py

import uuid
import pytest
from django.contrib.auth import get_user_model
from django.db import IntegrityError

User = get_user_model()


@pytest.mark.django_db
def test_create_user_with_email_and_password():
    """Должен создаваться активный пользователь с email и захэшированным паролем."""
    user = User.objects.create_user(
        email="user@example.com",
        password="secret123",
        first_name="John",
        last_name="Doe",
    )

    assert user.email == "user@example.com"
    assert user.first_name == "John"
    assert user.last_name == "Doe"
    # Пароль не хранится в открытом виде
    assert user.password != "secret123"
    assert user.check_password("secret123")

    # По умолчанию активный, но не staff и не superuser
    assert user.is_active is True
    assert user.is_staff is False
    assert user.is_superuser is False


@pytest.mark.django_db
def test_email_is_unique():
    """Нельзя создать двух пользователей с одинаковым email."""
    User.objects.create_user(email="unique@example.com", password="secret123")

    with pytest.raises(IntegrityError):
        User.objects.create_user(email="unique@example.com", password="another-pass")


@pytest.mark.django_db
def test_create_superuser_sets_flags():
    """У superuser должны выставляться is_staff и is_superuser."""
    admin = User.objects.create_superuser(
        email="admin@example.com",
        password="adminpass",
    )

    assert admin.is_staff is True
    assert admin.is_superuser is True
    assert admin.is_active is True


@pytest.mark.django_db
def test_public_id_is_uuid_and_unique():
    """У каждого пользователя свой UUID, он не пустой и не меняется после сохранения."""
    user1 = User.objects.create_user(email="u1@example.com", password="12345678")
    user2 = User.objects.create_user(email="u2@example.com", password="12345678")

    assert isinstance(user1.public_id, uuid.UUID)
    assert isinstance(user2.public_id, uuid.UUID)
    assert user1.public_id != user2.public_id

    original = user1.public_id
    # Пересохранение не должно менять public_id
    user1.first_name = "Changed"
    user1.save()
    user1.refresh_from_db()

    assert user1.public_id == original


@pytest.mark.django_db
def test_cannot_create_user_without_email():
    """Manager должен выбрасывать ValueError, если email не передан."""
    with pytest.raises(ValueError):
        User.objects.create_user(email="", password="secret123")
