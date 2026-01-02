docs/modules/kitchen_checklists.md
Kitchen & Checklists
1. Назначение

Модуль отвечает за:

отображение заказов на кухне;

шаги приготовления (чек-листы);

фиксацию выполнения шагов/статусов блюд.

Не отвечает за:

создание самих заказов (Orders);

управление персоналом.

2. Границы и ответственность

Делает:

создаёт кухонные тикеты для новых заказов;

отображает статус каждого тикета;

хранит чек-листы для стандартов приготовления;

фиксирует факт выполнения шагов.

Не делает:

не решает, как распределять заказы между поварами;

не занимается финансовой частью.

Инварианты:

тикет относится к одной кухне/локации;

тикет привязан к одному заказу;

чек-лист для тикета формируется из шаблона.

3. Модель данных
KitchenTicket

id

public_id (UUID)

org

order (FK → Order)

location (FK → Location)

status (pending, in_progress, ready, served, cancelled)

created_at, updated_at

ChecklistTemplate

id

public_id (UUID)

org

name

steps (JSON: список шагов с порядком)

ChecklistInstance

id

ticket (FK → KitchenTicket)

step_index

step_name

status (pending, done)

done_at

done_by (FK → User, опционально)

4. Входы
4.1. HTTP API
GET /api/v1/kitchen/tickets/

Активные тикеты по локации.

POST /api/v1/kitchen/tickets/{ticket_id}/start/

Перевод в in_progress.

POST /api/v1/kitchen/tickets/{ticket_id}/complete_step/
{
  "step_index": 1
}

POST /api/v1/kitchen/tickets/{ticket_id}/mark_ready/

Статус ready.

4.2. События

Слушает:

order.status_changed → created/confirmed для создания тикета.

Публикует:

kitchen.ticket_created

kitchen.ticket_updated

kitchen.ticket_ready

4.3. Команды

cleanup_old_tickets.

5. Выходы

данные для кухонного экрана;

SLA по времени приготовления (для Reporting).

6. Ошибки

TICKET_NOT_FOUND

TICKET_STATUS_INVALID_TRANSITION

CHECKLIST_STEP_NOT_FOUND

7. Связь с другими модулями

Зависит от:

Identity;

Orders;

Locations & Devices.

Используется:

Reporting;

Audit.

8. Тестирование

тикет создаётся при нужном статусе заказа;

запрещены некорректные переходы (ready → pending);

шаги чек-листа меняют статус корректно.

9. TODO

несколько линий кухни (pizza, grill, salad);

приоритезация тикетов;

push-уведомления.