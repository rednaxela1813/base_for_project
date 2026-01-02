# config/users/__init__.py

"""
Public entrypoint for the Users domain.

Важно:
- здесь НЕЛЬЗЯ импортировать модели или сервисы, чтобы не ловить AppRegistryNotReady
  при старте Django.
- модели берём через django.contrib.auth.get_user_model()
  или прямым импортом из config.users.models там, где это уже безопасно.
"""

from django.contrib.auth import get_user_model as _dj_get_user_model


def get_user_model():
    """
    Обёртка вокруг стандартного get_user_model, чтобы можно было писать:
    from config.users import get_user_model
    """
    return _dj_get_user_model()


__all__ = ["get_user_model"]
