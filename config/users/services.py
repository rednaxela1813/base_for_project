# config/users/services.py

from __future__ import annotations

import secrets
import string
from typing import TYPE_CHECKING

from django.contrib.auth import get_user_model
from django.core.exceptions import ObjectDoesNotExist
from django.db import transaction

from . import exceptions
from . import signals

if TYPE_CHECKING:
    # Используем тип только для подсказок, без реального импорта модели при старте Django
    from django.contrib.auth.models import AbstractUser as UserType
else:
    UserType = object


def _generate_temp_password(length: int = 12) -> str:
    """
    Примитивный генератор временного пароля.

    Для реальной политики сложности можно заменить на более продвинутый генератор.
    """
    alphabet = string.ascii_letters + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(length))


@transaction.atomic
def create_user(email: str, password: str | None = None, **extra_fields) -> UserType:
    """
    Сервисное создание пользователя.

    Обёртка над User.objects.create_user, которая дополнительно:
    - может кидать доменные исключения (например, UserAlreadyExistsError),
    - отправляет событие user_created.
    """
    User = get_user_model()

    # При конкурентных запросах окончательно защищает уникальный индекс на email,
    # но ранняя проверка даёт нам доменное исключение.
    if User.objects.filter(email=email).exists():
        raise exceptions.UserAlreadyExistsError()

    user = User.objects.create_user(email=email, password=password, **extra_fields)

    signals.user_created.send(sender=User, user=user)

    return user


@transaction.atomic
def deactivate_user(
    user: UserType,
    *,
    acting_user: UserType | None = None,
) -> UserType:
    """
    Мягкая деактивация учётной записи.

    Инварианты:
    - запрещаем superuser деактивировать самого себя (acting_user == user).
    """
    # Защита от самоблокировки суперпользователя
    if acting_user is not None and acting_user.id == user.id and user.is_superuser:
        raise exceptions.UserOperationNotAllowedError(
            "Superuser is not allowed to deactivate himself."
        )

    if not user.is_active:
        # Уже не активен – no-op
        return user

    user.is_active = False
    user.save(update_fields=["is_active"])

    # В качестве sender логично использовать сам класс пользователя
    signals.user_deactivated.send(sender=type(user), user=user)

    return user


@transaction.atomic
def activate_user(user: UserType) -> UserType:
    """
    Активация учётной записи.

    Если пользователь уже активен, поведение — no-op.
    """
    if user.is_active:
        return user

    user.is_active = True
    user.save(update_fields=["is_active"])

    signals.user_activated.send(sender=type(user), user=user)

    return user


@transaction.atomic
def set_temporary_password(user: UserType, *, length: int = 12) -> str:
    """
    Устанавливает пользователю временный пароль и помечает, что его нужно сменить.

    Возвращает сгенерированный пароль (его можно отправить по e-mail через
    другую подсистему).
    """
    temp_password = _generate_temp_password(length=length)

    user.set_password(temp_password)
    # поле must_change_password мы ожидаем на модели пользователя
    user.must_change_password = True
    user.save(update_fields=["password", "must_change_password"])

    signals.user_password_changed.send(sender=type(user), user=user)

    return temp_password


def get_user_by_public_id(public_id) -> UserType:
    """
    Возвращает пользователя по public_id.

    Если пользователь не найден — кидает UserNotFoundError,
    чтобы внешний код не зависел от сырых исключений ORM.
    """
    User = get_user_model()

    try:
        return User.objects.get(public_id=public_id)
    except ObjectDoesNotExist:
        raise exceptions.UserNotFoundError()


def get_user_by_email(email: str) -> UserType:
    """
    Возвращает пользователя по email.

    Если пользователь не найден — кидает UserNotFoundError.
    """
    User = get_user_model()

    try:
        return User.objects.get(email=email)
    except ObjectDoesNotExist:
        raise exceptions.UserNotFoundError()
