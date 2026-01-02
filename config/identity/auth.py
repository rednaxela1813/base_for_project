# config/identity/auth.py

from rest_framework.authentication import SessionAuthentication


class SessionAuthenticationNoCSRF(SessionAuthentication):
    """
    Session auth для API, который:
    - использует Django-сессию (client.force_login в тестах работает),
    - НО не требует CSRF (удобно для API и наших тестов).
    """

    def enforce_csrf(self, request):
        # Просто отключаем проверку CSRF
        return None
