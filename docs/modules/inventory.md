docs/modules/inventory.md
Inventory
1. Назначение

Модуль отвечает за:

склады;

складские остатки;

движения (приход, расход, списания, инвентаризации).

Не отвечает за:

рецептуры (Catalog & Recipes);

бухгалтерские проводки (Accounting Bridge).

2. Границы и ответственность

Делает:

хранит остатки по SKU/ингредиентам;

регистрирует движения;

предоставляет актуальные остатки и историю.

Не делает:

не принимает деньги;

не знает статусы заказов.

Инварианты:

каждое движение относится к одной org и, опционально, к локации;

остаток не может уходить в минус без специального режима;

все расчёты по остаткам должны быть воспроизводимы из списка движений.

3. Модель данных
Warehouse

id

public_id (UUID)

org

location (опционально, FK → Location)

name

created_at, updated_at

StockItem

id

public_id (UUID)

warehouse

product или ingredient

quantity (decimal)

unit

updated_at

(можно считать, что это денормализованный «кэш» поверх движений)

StockMovement

id

public_id (UUID)

org

warehouse

product/ingredient

type (in, out, waste, inventory_adjustment, auto_out)

quantity

unit

reason (строка/enum)

related_order (опционально, FK → Order via public_id)

created_at

4. Входы
4.1. HTTP API
GET /api/v1/inventory/stock/

Актуальные остатки.

POST /api/v1/inventory/movements/

Регистрация движения.

{
  "warehouse_id": "uuid-warehouse",
  "product_id": "uuid-ingredient",
  "type": "in",
  "quantity": "5.0",
  "unit": "kg",
  "reason": "supplier_delivery"
}

4.2. События

Слушает:

order.paid / order.item_produced (для auto_out по рецепту).

Публикует:

inventory.level_changed

inventory.movement_recorded

4.3. Команды

recalculate_stock_from_movements (на случай рассинхронизации).

5. Выходы

остатки для UI/отчётов;

события для Reporting/Accounting Bridge.

6. Ошибки

WAREHOUSE_NOT_FOUND

STOCK_ITEM_NOT_FOUND

INSUFFICIENT_STOCK

UNIT_MISMATCH

7. Связь с другими модулями

Зависит от:

Identity;

Locations & Devices;

Catalog & Recipes.

Используется:

Kitchen (есть ли ингредиенты);

Reporting;

Accounting Bridge.

8. Тестирование

приход увеличивает StockItem;

расход/списание уменьшает;

попытка списать больше — ошибка;

авто-списание по рецепту при order.paid.

9. TODO

партии (batch/lot);

сроки годности;

FIFO/LIFO.