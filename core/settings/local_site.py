# core/settings/local_sqlite.py
from .base import *

# БД для быстрого локального запуска тестов
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}
