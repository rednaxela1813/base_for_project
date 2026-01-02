docs/modules/accounting_bridge.md
Accounting Bridge
1. Назначение

Модуль отвечает за:

преобразование бизнес-событий (продажи, списания, зарплаты и т.п.) в бухгалтерские проводки;

экспорт данных в внешнюю бухгалтерскую систему (например, Money S3).

Не отвечает за:

внутреннюю логику бухгалтерии целиком (это может быть отдельная система);

интерфейс бухгалтера (UI — отдельная история).

2. Границы и ответственность

Делает:

хранит журнал бухгалтерских событий;

генерирует проводки по правилам;

формирует файлы/запросы для импорта во внешнюю систему.

Не делает:

не хранит полный план счетов (может хранить только маппинг);

не принимает деньги/оплаты — получает информацию от Payments.

Инварианты:

каждая проводка двойная (дебет/кредит);

сумма по документу сбалансирована (баланс = 0).

3. Модель данных
AccountingEvent

id

public_id (UUID)

org

source_type (order, inventory_movement, manual)

source_public_id

status (pending, posted, exported)

created_at, updated_at

JournalEntry

id

event (FK → AccountingEvent)

entry_no

debit_account

credit_account

amount

currency

ExportBatch

id

public_id (UUID)

org

created_at

file_path (если экспорт в файл)

status

4. Входы
4.1. HTTP/Service API

В основном — внутренний сервис, не внешний публичный API.

Методы:

POST /api/v1/accounting/events/from_order/

POST /api/v1/accounting/events/from_movement/

4.2. События

Слушает:

order.completed

payment.captured

inventory.movement_recorded

4.3. Команды

generate_export_batch (создать файл для Money S3);

rebuild_events_for_period.

5. Выходы

проводки в формате, пригодном для импорта;

статусы (что выгружено, что нет).

6. Ошибки

ACCOUNTING_MAPPING_MISSING (нет маппинга для типа операции);

ACCOUNTING_EVENT_ALREADY_POSTED;

ACCOUNTING_EXPORT_FAILED.

7. Связь с другими модулями

Зависит от:

Orders;

Payments;

Inventory.

Используется:

внешняя бухгалтерия;

Reporting.

8. Тестирование

генерация правильных проводок для типичного заказа;

корректная обработка возвратов/refunds;

формирование экспорта без дыр.

9. TODO

UI для настройки маппинга счётов;

поддержка нескольких форматов экспорта (XML/CSV/API).