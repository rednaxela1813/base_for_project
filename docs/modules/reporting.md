docs/modules/reporting.md
Reporting & Analytics
1. Назначение

Модуль отвечает за:

аналитические отчёты;

агрегацию данных из Orders, Payments, Inventory, CRM, IoT;

предоставление API для UI-дашбордов.

Не отвечает за:

хранение сырых данных (использует данные других модулей);

принятие бизнес-решений (только информация).

2. Границы и ответственность

Делает:

агрегирует данные по дням/неделям/месяцам;

считает ключевые метрики (оборот, маржа, средний чек, время приготовления);

даёт API для фильтрации.

Не делает:

не хранит первичные записи — только агрегаты;

не управляет пользователями/org.

Инварианты:

агрегаты могут быть пересчитаны из первичных данных;

org видит только свои отчёты.

3. Модель данных
DailySalesSummary

id

org

date

location

total_orders

total_revenue

avg_ticket

created_at, updated_at

ProductSalesSummary

id

org

date

product

qty_sold

revenue

И другие подобные агрегаты.

4. Входы
4.1. HTTP API
GET /api/v1/reports/sales/daily/

Параметры: from, to, location.

GET /api/v1/reports/products/top/

Топ продаваемых позиций.

4.2. События

Может слушать или запускаться по расписанию (cron):

читает данные из Orders/Payments/Inventory и пересчитывает агрегаты.

4.3. Команды

recalculate_reports_for_period.

5. Выходы

числовые показатели для графиков/таблиц;

экспорт отчётов (CSV/Excel).

6. Ошибки

REPORT_RANGE_INVALID

REPORT_TYPE_NOT_SUPPORTED

7. Связь с другими модулями

Зависит от:

Orders;

Payments;

Inventory;

CRM;

IoT.

Используется:

фронтенд-дашборд;

управление.

8. Тестирование

корректный расчёт daily sales для простого сценария;

фильтрация по локации;

пересчёт за период.

9. TODO

real-time отчёты;

кэширование;

экспорт в BI-системы.