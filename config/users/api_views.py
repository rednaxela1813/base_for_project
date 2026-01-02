# your_users_app/api/views.py

from django.contrib.auth import get_user_model
from rest_framework import generics
from rest_framework.exceptions import NotFound

from .serializers import UserAdminSerializer, UserAdminDetailSerializer
from .permissions import IsStaffOrSuperuser

from config.users import services  
from rest_framework.response import Response


User = get_user_model()


class UserAdminListView(generics.ListAPIView):
    """
    Административный список пользователей.
    """

    serializer_class = UserAdminSerializer
    permission_classes = [IsStaffOrSuperuser]

    def get_queryset(self):
        qs = User.objects.all().order_by("-date_joined")

        email = self.request.query_params.get("email")
        if email:
            qs = qs.filter(email__icontains=email)

        is_active = self.request.query_params.get("is_active")
        if is_active is not None:
            is_active_normalized = is_active.lower()
            if is_active_normalized in ("true", "1", "yes"):
                qs = qs.filter(is_active=True)
            elif is_active_normalized in ("false", "0", "no"):
                qs = qs.filter(is_active=False)

        return qs


class UserAdminDetailView(generics.RetrieveUpdateAPIView):
    """
    Детальный просмотр и частичное обновление пользователя по public_id.
    """

    serializer_class = UserAdminDetailSerializer
    permission_classes = [IsStaffOrSuperuser]
    lookup_field = "public_id"
    lookup_url_kwarg = "public_id"

    def get_object(self):
        """
        Не перехватываем доменные ошибки — пусть UserNotFoundError
        поднимется наверх, а DRF + наш кастомный хэндлер превратят
        её в корректный JSON-ответ.
        """
        public_id = self.kwargs[self.lookup_url_kwarg]
        # Важно: здесь используем доменный сервис, который при отсутствии
        # пользователя бросает UserNotFoundError.
        return services.get_user_by_public_id(public_id)

    
    def partial_update(self, request, *args, **kwargs):
        """
        Переопределяем partial_update, чтобы управлять is_active через доменные сервисы.

        - если в validated_data есть is_active=False → вызываем deactivate_user(...)
        - если is_active=True → activate_user(...)
        - is_staff (если передан) меняем напрямую на модели.
        """
        instance = self.get_object()

        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)

        validated = serializer.validated_data

        # Работа с is_active через доменные сервисы
        if "is_active" in validated:
            new_is_active = validated["is_active"]
            if new_is_active is False:
                services.deactivate_user(instance, acting_user=request.user)
            else:
                services.activate_user(instance)

        # Работа с is_staff – напрямую, внутри этого admin-API
        if "is_staff" in validated:
            instance.is_staff = validated["is_staff"]
            instance.save(update_fields=["is_staff"])

        # Обновляем instance из БД, чтобы serializer показывал актуальные данные
        instance.refresh_from_db()

        # отдаём данные после обновления
        out_serializer = self.get_serializer(instance)
        return  Response(out_serializer.data)

