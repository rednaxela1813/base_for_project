# config/identity/api_views.py

from __future__ import annotations

from django.contrib.auth import get_user_model
from rest_framework import permissions
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenBlacklistView
from rest_framework import status, views
from .models import OrganizationMember
from .serializers import MeSerializer, RegisterSerializer
from config.users import services as user_services
from config.identity import services as identity_services

User = get_user_model()


class MeView(APIView):
    """
    GET /api/v1/auth/me/

    Возвращает:
    - базовую информацию о текущем пользователе,
    - список организаций, в которых он состоит, с ролями.

    Требует:
    - аутентификацию (IsAuthenticated).
    """

    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        user: User = request.user

        memberships = (
            OrganizationMember.objects.filter(user=user)
            .select_related("org")
            .order_by("org__name")
        )

        org_items = [
            {
                "public_id": membership.org.public_id,
                "name": membership.org.name,
                "role": membership.role,
            }
            for membership in memberships
        ]

        payload = {
            "id": user.id,
            "email": user.email,
            "organizations": org_items,
        }

        serializer = MeSerializer(payload)
        return Response(serializer.data)


class RegisterView(APIView):
    """
    POST /api/v1/auth/register/

    Создаёт пользователя и, опционально, первую организацию.

    Вход:
    {
      "email": "user@example.com",
      "password": "qwerty123",
      "org_name": "My First Business"  # опционально
    }

    Выход:
    {
      "user": {
        "id": 1,
        "email": "user@example.com"
      },
      "organization": {
        "id": 10,
        "public_id": "uuid...",
        "name": "My First Business"
      } | null
    }
    """

    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        validated = serializer.validated_data

        email: str = validated["email"]
        password: str = validated["password"]
        org_name: str | None = validated.get("org_name")

        # создаём пользователя через доменный сервис Users
        user = user_services.create_user(email=email, password=password)

        org_payload = None

        # если передан org_name — создаём организацию и membership (owner)
        if org_name:
            org = identity_services.create_organization(name=org_name, owner=user)
            org_payload = {
                "id": org.id,
                "public_id": org.public_id,
                "name": org.name,
            }

        response_data = {
            "user": {
                "id": user.id,
                "email": user.email,
            },
            "organization": org_payload,
        }

        return Response(response_data, status=201)


class LoginView(TokenObtainPairView):
    """
    POST /api/v1/auth/login/

    Используем стандартный SimpleJWT TokenObtainPairView.

    Особенность:
    - в CustomUser определён USERNAME_FIELD = "email",
      поэтому SimpleJWT сам ожидает поля "email" и "password".
    """

    permission_classes = [permissions.AllowAny]
    # serializer_class оставляем по умолчанию (TokenObtainPairSerializer),
    # он учитывает USERNAME_FIELD пользовательской модели.




class LogoutView(views.APIView):
    """
    POST /api/v1/auth/logout/

    Принимает refresh-токен, добавляет его в blacklist.
    Для простоты и безопасности:
    - не требуем аутентификации (AllowAny),
    - при ошибках с токеном всё равно возвращаем 205 (как будто logout удался).
    """

    permission_classes = (AllowAny,)

    def post(self, request, *args, **kwargs):
        refresh_token = request.data.get("refresh")

        if not refresh_token:
            # Можно вернуть 400, но тесты это не проверяют.
            return Response(
                {
                    "error": {
                        "code": "AUTH_INVALID_TOKEN",
                        "message": "Refresh token is required",
                    }
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
        except Exception:
            # Если токен уже заблокирован/битый, мы не палимся — просто считаем, что logout "прошёл".
            pass

        # 205 RESET_CONTENT — нормально подходит под семантику "успешного выхода".
        return Response(status=status.HTTP_205_RESET_CONTENT)

