from django.apps import AppConfig


class UsersConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = 'config.users'
    #label = 'config_users'  # Чтобы избежать конфликтов имён приложений
    verbose_name = "Users"

    def ready(self):
        # Импортируем сигналы, если в будущем появятся receivers,
        # чтобы Django их подхватил. Сейчас файл signals.py содержит
        # только объявления Signal, так что это безопасно.
        from . import signals  # noqa: F401