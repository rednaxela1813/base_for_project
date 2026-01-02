# your_users_app/api/serializers.py

from django.contrib.auth import get_user_model
from rest_framework import serializers

User = get_user_model()


class UserAdminSerializer(serializers.ModelSerializer):
    """
    Сериализатор для административного списка пользователей.
    """

    class Meta:
        model = User
        fields = [
            "public_id",
            "email",
            "first_name",
            "last_name",
            "is_active",
            "is_staff",
            "is_superuser",
            "date_joined",
        ]
        read_only_fields = fields


class UserAdminDetailSerializer(serializers.ModelSerializer):
    """
    Сериализатор для детального просмотра и PATCH.

    Разрешаем менять только:
    - is_active (через доменные сервисы),
    - is_staff (прямо на модели).
    Остальные поля – только для чтения.
    """

    class Meta:
        model = User
        fields = [
            "public_id",
            "email",
            "first_name",
            "last_name",
            "is_active",
            "is_staff",
            "is_superuser",
            "date_joined",
        ]
        read_only_fields = [
            "public_id",
            "email",
            "first_name",
            "last_name",
            "is_superuser",
            "date_joined",
        ]
