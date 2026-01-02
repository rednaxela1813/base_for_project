# users/managers.py

from typing import Any

from django.contrib.auth.base_user import BaseUserManager
from django.utils.translation import gettext_lazy as _


class CustomUserManager(BaseUserManager):
    """
    Менеджер для модели CustomUser.

    Основные особенности:
    - Login по email, а не по username.
    - Email обязателен и уникален.
    """

    use_in_migrations = True

    def _create_user(self, email: str, password: str | None, **extra_fields: Any):
        """
        Базовый метод создания пользователя.

        Не должен вызываться напрямую, только через create_user / create_superuser.
        """
        if not email:
            raise ValueError(_("The email must be set"))

        # Нормализуем email (нижний регистр доменной части и т.п.)
        email = self.normalize_email(email)

        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email: str, password: str | None = None, **extra_fields: Any):
        """
        Создание обычного пользователя.

        По умолчанию:
        - is_staff=False
        - is_superuser=False
        - is_active=True
        """
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        # Пользователь по умолчанию активен (в рамках этого домена)
        extra_fields.setdefault("is_active", True)

        return self._create_user(email, password, **extra_fields)

    def create_superuser(
        self, email: str, password: str | None = None, **extra_fields: Any
    ):
        """
        Создание суперпользователя.

        Гарантируем, что
        - is_staff=True
        - is_superuser=True
        """
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError(_("Superuser must have is_staff=True."))
        if extra_fields.get("is_superuser") is not True:
            raise ValueError(_("Superuser must have is_superuser=True."))

        return self._create_user(email, password, **extra_fields)
