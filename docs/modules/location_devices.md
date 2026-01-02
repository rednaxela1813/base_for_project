docs/modules/locations_devices.md
Locations & Devices
1. Назначение

Модуль отвечает за:

локации (рестораны, кухни, склады, точки выдачи);

устройства, привязанные к локациям (кассы, терминалы, киоски, IoT-устройства);

привязку локаций и устройств к организациям;

статусы устройств (online/offline/maintenance).

Не отвечает за:

заказы, платежи, кухню;

расписания смен, графики сотрудников.

2. Границы и ответственность
Делает

хранит локации и устройства;

связывает org → location → device;

валидирует, что устройство принадлежит организации и локации;

даёт информацию другим модулям: «где находится заказ/устройство».

Не делает

не хранит бизнес-логику смен;

не управляет пользователями (это Identity);

не выполняет сами операции POS/IoT.

Инварианты

каждая локация принадлежит одной организации;

каждое устройство привязано к одной локации;

устройства не перескакивают между org без явного действия сервиса;

для внешнего мира локации и устройства идентифицируются через public_id (UUID).

3. Модель данных (упрощённо)
Location

id (int PK)

public_id (UUID, unique)

org (FK → Organization)

name

type (restaurant / kitchen / warehouse / pickup_point)

address (строка + возможно структура)

timezone

is_active (bool)

created_at, updated_at

Device

id (int PK)

public_id (UUID, unique)

org (FK → Organization)

location (FK → Location)

type (pos / kiosk / terminal / display / scale / sensor)

status (online / offline / maintenance)

serial_number (опционально)

metadata (JSONB)

created_at, updated_at

4. Входы
4.1. HTTP API
GET /api/v1/locations/

Список локаций текущей org.

Ответ

[
  {
    "public_id": "uuid-location",
    "name": "Main restaurant",
    "type": "restaurant",
    "timezone": "Europe/Bratislava",
    "is_active": true
  }
]

POST /api/v1/locations/

Создать локацию.

{
  "name": "Kitchen 1",
  "type": "kitchen",
  "timezone": "Europe/Bratislava",
  "address": "Some address"
}

GET /api/v1/locations/{location_id}/devices/

Список устройств локации.

POST /api/v1/devices/

Создать устройство (с привязкой к org+location).

{
  "location_id": "uuid-location",
  "type": "pos",
  "serial_number": "POS-12345"
}

4.2. События

Публикует:

location.created

device.created

device.status_changed (online/offline)

Слушает:

organization.deleted (от Identity) — для cleanup.

4.3. Административные команды

reassign_device (скрипт/management команда для переноса устройств между локациями/org).

5. Выходы

сервисы, которые отвечают:

get_location_by_public_id(uuid)

get_devices_for_location(location)

данные о статусах устройств для Kitchen, POS, Reporting.

6. Ошибки и статусы

Примеры кодов:

LOCATION_NOT_FOUND

DEVICE_NOT_FOUND

LOCATION_ACCESS_DENIED

DEVICE_ACCESS_DENIED

DEVICE_STATUS_INVALID

7. Связь с другими модулями

Зависит от:

Identity & Orgs (для org);

ничего из доменов.

Используется:

Orders (у заказа есть location);

Payments (привязка к terminal);

Kitchen (какая кухня обслуживает заказ);

IoT (какие устройства/сенсоры на локации).

8. Тестирование (TDD)
Unit (services)

создание локации с org;

создание устройства и привязка к location;

смена статуса устройства;

попытка привязать устройство к чужой org → ошибка.

API

пользователь видит только локации своей org;

нельзя создавать устройства для чужой org;

фильтрация по типу/location.

9. TODO

геокоординаты для адресов;

зона доставки (radius);

группировка устройств по зонам внутри локации.

docs/modules/audit_logs.md
Audit & Logs
1. Назначение

Модуль отвечает за:

бизнес-аудит (кто, что и когда сделал);

тех.логи важных событий;

предоставление истории действий для расследований и отчётов.

Не отвечает за:

хранение сырых debug-логов (это скорее уровень инфраструктуры).

2. Границы и ответственность

Делает:

сохраняет события аудита;

даёт API для чтения истории;

обеспечивает неизменяемость записей (логически).

Не делает:

авторизацию (кто имеет право менять данные — решает Identity/домен);

realtime мониторинг (это может быть другой сервис).

Инварианты:

событие аудита после записи не изменяется (только помечается как аннулированное при необходимости);

всегда есть org, actor (если есть пользователь), timestamp и action.

3. Модель данных
AuditLog

id (int PK)

public_id (UUID)

org (FK → Organization)

actor (FK → User, nullable для системных событий)

action (строка-код: order.created, payment.captured)

object_type ("Order", "Payment", и т.п.)

object_public_id (UUID)

metadata (JSONB: параметры, старые/новые значения)

created_at (timestamp)

4. Входы
4.1. HTTP API (read-only)
GET /api/v1/audit/

Фильтры:

по org (обязательно)

по actor

по action

по дате

Ответ

[
  {
    "public_id": "uuid-log",
    "action": "order.status_changed",
    "actor": "user@example.com",
    "object_type": "Order",
    "object_public_id": "uuid-order",
    "created_at": "2026-01-01T12:00:00Z",
    "metadata": {
      "from": "created",
      "to": "paid"
    }
  }
]

4.2. События

Слушает:

доменные события (order.created, payment.captured и т.п.).

Публикует:

нет (обычно это конечная точка для записи).

4.3. Команды

export_audit_log (генерация выгрузок, CSV/JSON).

5. Выходы

данные для UI истории изменений;

отчёты по действиям пользователей;

трассировка для расследований.

6. Ошибки

AUDIT_ACCESS_DENIED — попытка читать события другой org;

AUDIT_FILTER_INVALID.

7. Связь с другими модулями

Зависит от:

Identity (User, org);

Используется:

всеми: Orders, Payments, Inventory, CRM и т.п.

8. Тестирование

запись события когда меняется статус заказа;

запись события при смене роли пользователя;

фильтрация по org/actor/action.

9. TODO

retention-политика;

интеграция с SIEM;

маскирование чувствительных данных в metadata.