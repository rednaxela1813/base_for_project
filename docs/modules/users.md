Users (CustomUser)
1. Назначение

Модуль Users отвечает за:

базовую модель пользователя (CustomUser);

учётные записи и их статусы;

пароль, e-mail, базовый профиль;

технические операции с пользователем (создание, блокировка, смена пароля/временный пароль);

единый формат доменных ошибок по пользователю.

Не отвечает за:

принадлежность к организациям (это модуль Identity & Orgs);

роли и права внутри организации;

JWT-токены, логин/логаут по публичному API (это Identity & Orgs);

CRM-профиль гостя, маркетинговые согласия (это CRM & Loyalty).

Users — это единый источник истины по пользователю во всём проекте.

2. Границы и ответственность
Делает

определяет CustomUser как глобальную модель пользователя;

обеспечивает уникальность email;

хранит статусы (is_active, в будущем — дополнительные статусы);

предоставляет доменные сервисы (Python-уровень, config.users.services):

create_user(email, password, **extra_fields);

activate_user(user);

deactivate_user(user, acting_user=None) с защитой от самоблокировки суперюзера;

set_temporary_password(user) — генерация временного пароля и установка флага “нужно сменить пароль”;

get_user_by_public_id(public_id);

get_user_by_email(email).

генерирует доменные события (Django-сигналы, config.users.signals);

предоставляет административный HTTP-API для superadmin/staff:

GET /api/v1/users/ — список пользователей с фильтрами;

GET /api/v1/users/{public_id}/ — детальная информация;

PATCH /api/v1/users/{public_id}/ — управление флагами is_active, is_staff через доменные сервисы.

Не делает

не занимается организациями, ролями, правами;

не реализует бизнес-логики регистрации, приглашений и восстановления пароля — это зона Identity & Orgs;

не отвечает за клиентские/маркетинговые данные (CRM-профили, согласия и т.п.).

Инварианты

email уникален во всей системе;

email — основной идентификатор логина (USERNAME_FIELD = "email");

пользователь может быть inactive, но запись при этом сохраняется (для истории/аудита);

во внешних API пользователь идентифицируется через public_id (UUID), а не через integer id.

3. Модель данных (упрощённо)
CustomUser

id — внутренний PK (int);

public_id — UUID, уникальный, неизменяемый, для внешних API;

email — уникальный, обязательный;

password — хэш пароля (обрабатывается стандартными средствами Django);

first_name — опционально;

last_name — опционально;

is_active — bool, активен ли пользователь;

is_staff — bool (доступ в админку);

is_superuser — bool;

date_joined — дата регистрации;

last_login — последняя авторизация (стандартное поле Django);

(опционально, при включении логики временного пароля) флаг “нужно сменить пароль”.

CustomUserManager

create_user(email, password=None, **extra_fields):

создаёт активного пользователя;

требует email;

хэшует пароль.

create_superuser(email, password=None, **extra_fields):

устанавливает is_staff=True, is_superuser=True;

валидирует, что флаги не противоречат суперюзеру.

4. Входы
4.1. HTTP API (административный слой)

Реализован отдельным слоем API (DRF) поверх домена (config.users.api_views, config.users.serializers, config.users.api_urls).

Эндпоинты:

GET /api/v1/users/ — список пользователей
Доступ: только is_staff=True / is_superuser=True.

Поддерживаемые фильтры (через query-params):

email (поиск по email, обычно icontains);

is_active;

date_joined_before, date_joined_after (если включены в сериализатор/фильтры).

GET /api/v1/users/{public_id}/ — детальная информация о пользователе
Доступ: только staff/superuser.

PATCH /api/v1/users/{public_id}/ — частичное обновление административных флагов
Доступ: только staff/superuser.

Поддерживаемые поля в payload:

is_active — деактивация/активация через доменные сервисы:

False → deactivate_user(user, acting_user=request.user);

True → activate_user(user).

is_staff — изменение флага для доступа в админку (меняется напрямую на модели).

Все ошибки домена (UserError и наследники) проходят через единый DRF-адаптер ошибок и возвращаются в общем формате.

Публичный API регистрации/логина здесь не реализуется и будет частью отдельного модуля Identity & Orgs.

4.2. Сервисный API (Python-уровень)

Публичная точка входа: config.users.services.

Основные функции:

create_user(email, password, **extra_fields) — базовое создание пользователя;

activate_user(user) — активация;

deactivate_user(user, acting_user=None) — мягкая деактивация:

запрещает суперюзеру деактивировать самого себя (бросает UserOperationNotAllowedError).

set_temporary_password(user) — установка временного пароля + флаг “нужно сменить пароль” (и соответствующее событие);

get_user_by_public_id(public_id) — поиск пользователя по UUID:

при отсутствии — UserNotFoundError.

get_user_by_email(email) — поиск по email:

при отсутствии — UserNotFoundError.

4.3. События (сигналы)

Публикует Django-сигналы (в модуле config.users.signals):

user_created (при создании пользователя — если включим в сервисы создание пользователя здесь);

user_activated;

user_deactivated;

user_password_changed (включая сценарий временного пароля).

Слушает:

обычно ничего (Users — источник истины по пользователю).

5. Выходы

CustomUser как глобальная сущность для всех модулей.

Сигналы об изменении статуса пользователя для:

Identity & Orgs (привязка к организациям, управление членством);

Audit (кто что сделал, actor);

Orders (кто создал/изменил заказ);

Kitchen (кто взял тикет в работу);

CRM (если часть B2B-клиентов основана на CustomUser);

Reporting (отчётность по действиям пользователей).

6. Ошибки и статусы

Доменные ошибки определены в config.users.exceptions:

UserError — базовый класс (имеет code, message, http_status, метод to_dict()).

UserAlreadyExistsError — code="USER_ALREADY_EXISTS", http_status=400.

UserNotFoundError — code="USER_NOT_FOUND", http_status=404.

UserInactiveError — code="USER_INACTIVE", http_status=403.

UserOperationNotAllowedError — code="USER_OPERATION_NOT_ALLOWED", http_status=403.

Формат ошибок API

Все доменные UserError, долетающие до DRF-слоя, адаптируются через кастомный exception handler config.users.api_exceptions.custom_exception_handler в общий формат:

{
  "error": {
    "code": "USER_ALREADY_EXISTS",
    "message": "User with this email already exists"
  }
}


Примеры:

попытка создать пользователя с уже существующим email → USER_ALREADY_EXISTS, 400;

попытка прочитать/изменить пользователя по несуществующему public_id → USER_NOT_FOUND, 404;

операции над неактивным пользователем → USER_INACTIVE, 403;

попытка суперюзерa деактивировать самого себя через admin API → USER_OPERATION_NOT_ALLOWED, 403.

7. Связь с другими модулями

Зависит от:

только базовых вещей Django и DRF:

django.contrib.auth, contenttypes;

DRF (для admin-API-слоя и адаптера ошибок).

Используется:

всеми модулями, где есть ссылка на пользователя:

Identity & Orgs — организации, роли, членство;

Audit — кто совершил действие;

Orders — автор/изменивший заказ;

Kitchen — повара/операторы, взявшие тикеты;

CRM — владельцы B2B-аккаунтов (если используем CustomUser);

Reporting — отчёты по действиям.

Запрет:

никаких других модулей, определяющих свою отдельную модель пользователя;

пользовательские данные всегда идут через CustomUser + отдельные профили/сущности, если нужны дополнительные данные.

8. Тестирование (TDD)
Unit-тесты моделей и менеджера (tests/users/test_models.py)

test_create_user_with_email_and_password()

создаётся активный пользователь;

email сохраняется как есть;

пароль хэшуется.

test_email_is_unique()

попытка создать двух пользователей с одинаковым email → ошибка.

test_create_superuser_sets_flags()

is_staff=True, is_superuser=True.

test_public_id_is_uuid_and_unique()

у каждого пользователя свой UUID;

UUID не меняется после сохранения.

test_cannot_create_user_without_email()

менеджер выбрасывает корректную ошибку.

Тесты сервисного слоя (tests/users/test_services.py)

test_activate_deactivate_user()

deactivate_user → is_active=False;

activate_user → is_active=True;

соответствующие сигналы стреляют.

test_cannot_deactivate_superuser_self()

защита от самоблокировки суперюзера:

бросается UserOperationNotAllowedError.

test_set_temporary_password_sets_flag_and_emits_event()

временный пароль устанавливается;

флаг “нужно сменить пароль” включается;

стреляется user_password_changed.

test_get_user_by_public_id_*, test_get_user_by_email_*

успешный поиск пользователя;

при отсутствии бросается UserNotFoundError.

Тесты admin-API

Разнесены по нескольким файлам:

tests/users/test_admin_api_list.py (или часть в test_admin_api.py):

staff-пользователь может смотреть список пользователей;

обычный пользователь не имеет доступа к GET /api/v1/users/.

tests/users/test_admin_api_detail.py:

staff-пользователь может получить детальную информацию;

обычный пользователь не имеет доступа к GET /api/v1/users/{public_id}/;

staff может изменять is_active / is_staff через PATCH.

tests/users/test_admin_api_errors.py:

test_patch_self_deactivate_returns_domain_error_format:

суперюзер пытается деактивировать себя;

приходит 403 с {"error": {"code": "USER_OPERATION_NOT_ALLOWED", ...}}.

test_user_detail_not_found_returns_domain_error_format:

запрос к несуществующему public_id;

приходит 404 с {"error": {"code": "USER_NOT_FOUND", ...}}.

9. TODO / будущее развитие

email-verification (подтверждение адреса при регистрации);

парольные политики (минимальная длина, сложность, история паролей);

2FA-флаги (скорее в модуле Identity, но хранение может быть в CustomUser или связанном профиле);

поля language и timezone на уровне пользователя;

полноценная логика временного пароля и сценариев “must_change_password при следующем входе”.

10. Как подключить модуль в проект

Минимальная интеграция:

# settings.py

INSTALLED_APPS = [
    # ...
    "config.users",
    # ...
]

AUTH_USER_MODEL = "users.CustomUser"

REST_FRAMEWORK = {
    # ...
    "EXCEPTION_HANDLER": "config.users.api_exceptions.custom_exception_handler",
}


В urls.py:

from django.urls import path, include

urlpatterns = [
    # ...
    path("api/v1/users/", include("config.users.api_urls")),
]


На Python-уровне:

from config import users

user = users.services.get_user_by_email("admin@example.com")

