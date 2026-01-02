docs/modules/payments.md
Payments
1. Назначение

Модуль отвечает за:

записи о платежах по заказам;

статусы платежей (pending/authorized/captured/refunded/voided);

связь с терминалами / POS-интеграциями.

Не отвечает за:

фискализацию напрямую (это POS/Integrations);

бухгалтерские проводки (Accounting Bridge).

2. Границы и ответственность

Делает:

создаёт Payment для заказа;

управляет статусами с учётом бизнес-правил;

хранит связи с внешними транзакциями (acquirer_id, receipt_id).

Не делает:

не взаимодействует напрямую с терминалом (это POS Integrations);

не хранит детали карты.

Инварианты:

сумма платежа ≥ 0;

один заказ может иметь несколько платежей (split);

сумма captured не может превышать сумму authorized;

сумма refunded не может превышать сумму captured.

3. Модель данных
Payment

id

public_id (UUID)

org

order (FK → Order)

amount

currency

status (pending, authorized, captured, refunded, voided)

tender_type (cash, card, wallet, online)

external_id (ID в системе эквайера/терминала)

idempotency_key

captured_at, refunded_at

created_at, updated_at

4. Входы
4.1. HTTP API
POST /api/v1/payments/authorize/
{
  "order_id": "uuid-order",
  "amount": "10.00",
  "tender_type": "card",
  "idempotency_key": "random-string"
}

POST /api/v1/payments/capture/
{
  "payment_id": "uuid-payment",
  "amount": "10.00"
}

POST /api/v1/payments/refund/
{
  "payment_id": "uuid-payment",
  "amount": "5.00"
}

4.2. События

Публикует:

payment.authorized

payment.captured

payment.refunded

payment.voided

Слушает:

вебхуки от POS Integrations (уведомления об успешных/неуспешных операциях).

4.3. Команды

expire_pending_authorizations (по тайм-ауту).

5. Выходы

данные для Orders (для смены статуса на paid);

данные для Accounting Bridge;

аналитика платежей.

6. Ошибки

PAYMENT_NOT_FOUND

PAYMENT_INVALID_STATUS

PAYMENT_EXCEEDS_AUTHORIZED_AMOUNT

PAYMENT_REFUND_TOO_LARGE

PAYMENT_IDEMPOTENCY_CONFLICT

7. Связь с другими модулями

Зависит от:

Identity;

Orders.

Используется:

POS Integrations;

Reporting;

Accounting Bridge.

8. Тестирование

happy path: authorize → capture;

двойной capture с тем же idempotency_key не создаёт дубль;

неверный переход статуса → ошибка;

расчёт доступной суммы для refund.

9. TODO

частичная capture;

tips (чаевые);

разделение по методам оплаты в одном заказе