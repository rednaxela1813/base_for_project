# users/api_exceptions.py

from rest_framework.views import exception_handler as drf_exception_handler
from rest_framework.response import Response

from . import exceptions as user_exceptions


def custom_exception_handler(exc, context):
    """
    Кастомный обработчик исключений DRF для доменных ошибок Users.

    Если прилетает UserError (или наследник), то:
    - используем exc.http_status,
    - возвращаем exc.to_dict().

    Остальные исключения отдаём стандартному DRF-handler'у.
    """

    if isinstance(exc, user_exceptions.UserError):
        return Response(exc.to_dict(), status=exc.http_status)

    # Всё остальное — как обычно
    return drf_exception_handler(exc, context)
