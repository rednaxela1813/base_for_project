docs/modules/crm_loyalty.md
CRM & Loyalty
1. Назначение

Модуль отвечает за:

клиентов (гостей);

их визиты/покупки;

бонусные баллы, скидки, акции.

Не отвечает за:

сами заказы (Orders) — только привязка к клиенту;

расчёт P&L (это Reporting/Accounting).

2. Границы и ответственность

Делает:

хранит клиентов (согласия, контакты);

рассчитывает и хранит бонусы;

применяет правила скидок/акций.

Не делает:

не обрабатывает платежи;

не создаёт заказы.

Инварианты:

клиент принадлежит одной org;

бонусный баланс не уходит в минус;

соблюдаются флаги consent (GDPR).

3. Модель данных
Customer

id

public_id (UUID)

org

phone/email

name

consent_marketing (bool)

created_at, updated_at

Visit

id

public_id (UUID)

customer

order (FK → Order)

visited_at

LoyaltyWallet

id

public_id (UUID)

customer

balance (decimal)

updated_at

LoyaltyTransaction

id

wallet

amount

type (earn, spend, adjust)

reason

created_at

4. Входы
4.1. HTTP API
POST /api/v1/crm/customers/

Создание/регистрация клиента.

{
  "phone": "+421...",
  "email": "user@example.com",
  "name": "John",
  "consent_marketing": true
}

POST /api/v1/crm/customers/{id}/earn/

Начисление бонусов.

{
  "amount": "1.5",
  "reason": "order_completed",
  "order_id": "uuid-order"
}

POST /api/v1/crm/customers/{id}/spend/

Списание.

4.2. События

Слушает:

order.completed: начисление;

order.refunded: корректировка.

Публикует:

loyalty.points_earned

loyalty.points_spent

4.3. Команды

migrate_customers_from_csv.

5. Выходы

данные о клиентах;

бонусный баланс;

статистика по визитам.

6. Ошибки

CUSTOMER_NOT_FOUND

LOYALTY_WALLET_NOT_FOUND

LOYALTY_INSUFFICIENT_BALANCE

CONSENT_REQUIRED

7. Связь с другими модулями

Зависит от:

Identity (org);

Orders.

Используется:

Reporting;

Marketing (в будущем).

8. Тестирование

начисление за заказ;

невозможность списать больше, чем есть;

соблюдение consent (например, не отправлять маркетинг кому нельзя).

9. TODO

сегментация клиентов;

купоны/промокоды;

интеграция с email/SMS.