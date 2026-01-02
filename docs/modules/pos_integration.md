docs/modules/pos_integrations.md
Fiscal / POS Integrations
1. Назначение

Модуль отвечает за:

интеграцию с внешними фискальными решениями и кассовым ПО;

адаптеры под конкретных вендоров;

унифицированный интерфейс для Payments/Orders.

Не отвечает за:

хранение первичных бизнес-данных (это остаётся в Payments/Orders);

UI кассы.

2. Границы и ответственность

Делает:

определяет абстрактный порт (interface) для POS/фискальных систем;

реализует драйверы для конкретных вендоров (FiskalPro и т.п.);

обрабатывает ответы/ошибки;

обеспечивает идемпотентность внешних запросов.

Не делает:

сам не создаёт Payment/Order — только вызывает их сервисы.

Инварианты:

каждый внешний запрос имеет idempotency_key;

ответы маппятся в стандартизированные статусы (success/declined/error).

3. Модель/архитектура
Концептуально

PosGateway (сервис/порт) — общая точка входа:

authorize_payment(order, amount, terminal)

capture_payment(payment)

refund_payment(payment, amount)

VendorDriver (адаптер) — реализация под конкретный вендор:

FiskalProDriver

AnotherVendorDriver

Модели (минимум)
PosTerminal

id

public_id (UUID)

org

device (FK → Device)

vendor (fiskalpro, …)

config (JSON: токены, настройки)

PosTransaction

id

public_id (UUID)

payment (FK → Payment)

terminal (FK → PosTerminal)

request_payload (JSON)

response_payload (JSON)

status (pending, success, declined, error)

created_at, updated_at

4. Входы
4.1. Service API (внутренний)

Вызывается Payments:

pos_gateway.authorize(payment, terminal)

pos_gateway.capture(payment)

pos_gateway.refund(payment, amount)

4.2. Вебхуки
POST /api/v1/pos/webhook/{vendor}/

Приём callback’ов от вендора.

5. Выходы

обновление статусов Payment;

события payment.authorized, payment.captured и т.п.;

лог PosTransaction для диагностики.

6. Ошибки

POS_VENDOR_NOT_SUPPORTED

POS_TERMINAL_NOT_CONFIGURED

POS_NETWORK_ERROR

POS_RESPONSE_INVALID

7. Связь с другими модулями

Зависит от:

Payments;

Locations & Devices.

Используется:

только из Payments (и косвенно Orders).

8. Тестирование

симуляция успешного и неуспешного ответа вендора;

ретраи при временной ошибке сети;

корректная работа idempotency.

9. TODO

поддержка нескольких терминалов на одну локацию;

роутинг по типу платежа/банку;

эмулятор вендора для локальной разработки.