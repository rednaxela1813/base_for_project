# users/models.py

import uuid as uuid_lib

from django.contrib.auth.base_user import AbstractBaseUser
from django.contrib.auth.models import PermissionsMixin
from django.db import models
from django.utils import timezone

from .managers import CustomUserManager


class CustomUser(AbstractBaseUser, PermissionsMixin):
    """
    Глобальная модель пользователя системы.

    Инварианты:
    - email уникален во всей системе (основной логин).
    - public_id — внешний идентификатор (UUID), неизменяемый.
    - запись пользователя не удаляется физически при деактивации (is_active=False).
    """

    # Внутренний PK (int) — стандартный AutoField Django.
    id = models.BigAutoField(primary_key=True)

    # Внешний идентификатор (используется во внешних API вместо int id).
    public_id = models.UUIDField(
        default=uuid_lib.uuid4,
        editable=False,
        unique=True,
        help_text="Public UUID used to identify the user in external systems.",
    )

    # Основной логин и уникальный идентификатор.
    email = models.EmailField(
        unique=True,
        db_index=True,
        help_text="Email address, used as the main login identifier.",
    )

    first_name = models.CharField(
        max_length=150,
        blank=True,
        help_text="Optional first name.",
    )
    last_name = models.CharField(
        max_length=150,
        blank=True,
        help_text="Optional last name.",
    )

    # Флайги активности и прав доступа
    is_active = models.BooleanField(
        default=True,
        help_text="Designates whether this user should be treated as active.",
    )
    is_staff = models.BooleanField(
        default=False,
        help_text="Designates whether the user can log into the admin site.",
    )

    # Стандартные поля аудита/времени
    date_joined = models.DateTimeField(
        default=timezone.now,
        help_text="The date and time when the user account was created.",
    )

    # Флаг "пользователь должен сменить пароль при следующем логине".
    must_change_password = models.BooleanField(
        default=False,
        help_text="If True, user must change password on next login.",
    )

    # В будущем:
    language = models.CharField(
        max_length=10,
        blank=True,
        help_text="Preferred language code (e.g. 'en', 'sk').",
    )
    timezone = models.CharField(
        max_length=50,
        blank=True,
        help_text="Preferred timezone name (e.g. 'Europe/Bratislava').",
    )

    objects = CustomUserManager()

    # Указываем, что логинимся по email
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS: list[str] = []  # Для createsuperuser дополнительно не требуем username

    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"
        ordering = ["-date_joined"]

    def __str__(self) -> str:  # pragma: no cover - чисто удобство
        # Для отображения в админке и логах
        if self.first_name or self.last_name:
            return f"{self.email} ({self.first_name} {self.last_name})".strip()
        return self.email
