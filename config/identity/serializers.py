# config/identity/serializers.py

from __future__ import annotations

from rest_framework import serializers


class MeOrganizationSerializer(serializers.Serializer):
    """
    Представление организации в ответе /api/v1/auth/me/.

    Здесь мы не сериализуем саму модель Organization напрямую, а
    работаем с «плоским» объектом вида:
    {
        "public_id": <uuid>,
        "name": "Org Name",
        "role": "member" | "admin" | "owner"
    }

    Это позволяет гибко формировать данные на уровне view
    (через join OrganizationMember + Organization), не связывая
    сериализатор с конкретной структурой ORM.
    """

    public_id = serializers.UUIDField()
    name = serializers.CharField()
    role = serializers.CharField()


class MeSerializer(serializers.Serializer):
    """
    Сериализатор для ответа /api/v1/auth/me/.

    Структура ответа:
    {
      "id": 1,
      "email": "user@example.com",
      "organizations": [
        {
          "public_id": "...",
          "name": "Org One",
          "role": "member"
        },
        ...
      ]
    }
    """

    id = serializers.IntegerField()
    email = serializers.EmailField()
    organizations = MeOrganizationSerializer(many=True)
    
    
    
class RegisterSerializer(serializers.Serializer):
    """
    Входные данные для POST /api/v1/auth/register/.

    org_name опционален — если не передан, создаём только пользователя.
    """

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=6)
    org_name = serializers.CharField(
        required=False,
        allow_blank=True,
        allow_null=True,
    )
