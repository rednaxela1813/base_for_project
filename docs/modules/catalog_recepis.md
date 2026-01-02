docs/modules/catalog_recipes.md
Catalog & Recipes
1. Назначение

Модуль отвечает за:

каталог товаров и услуг;

меню (пиццы, бургеры, напитки);

ингредиенты;

рецептуры (из чего состоит блюдо и в каком количестве).

Не отвечает за:

цены с учётом акций (это CRM/промо);

остатки (это Inventory).

2. Границы и ответственность

Делает:

хранит продукты (SKU, меню-позиции);

хранит ингредиенты и их единицы измерения;

хранит рецепты: «1 Маргарита = 200 г теста + 100 г сыра + 50 г соуса».

Не делает:

списания со склада;

расчёт себестоимости (только базовая информация, расчёт может быть в Reporting/Inventory).

Инварианты:

рецепт может ссылаться только на ингредиенты той же org;

продукт может быть без рецепта (например, услуга/готовый продукт).

3. Модель данных
Product

id

public_id (UUID)

org (FK → Organization)

name

sku (уникально в рамках org)

type (menu_item / ingredient_sku / service)

base_price (decimal)

is_active

created_at, updated_at

Ingredient

id

public_id (UUID)

org

name

unit (g, kg, ml, l, pcs)

RecipeComponent

id

product (FK → Product, type=menu_item)

ingredient (FK → Ingredient)

quantity (decimal)

unit (должен совпадать с unit ингредиента)

4. Входы
4.1. HTTP API
GET /api/v1/catalog/products/

Фильтры: type, is_active.

POST /api/v1/catalog/products/
{
  "name": "Margherita",
  "sku": "PIZZA_MARGHERITA",
  "type": "menu_item",
  "base_price": "8.50"
}

GET /api/v1/catalog/products/{product_id}/recipe/

Получить рецепт.

POST /api/v1/catalog/products/{product_id}/recipe/
{
  "components": [
    {"ingredient_id": "uuid-flour", "quantity": "200", "unit": "g"},
    {"ingredient_id": "uuid-cheese", "quantity": "100", "unit": "g"}
  ]
}

4.2. События

Публикует:

product.created

product.updated

recipe.updated

4.3. Команды

import_catalog_from_csv

clone_menu_from_org_to_org (в будущем).

5. Выходы

данные для Orders (что можно заказать);

данные для Inventory (что и в каком количестве должно списаться на порцию);

базовая цена для Pricing/CRM.

6. Ошибки

PRODUCT_NOT_FOUND

INGREDIENT_NOT_FOUND

RECIPE_INVALID (несоответствие units/количества).

7. Связь с другими модулями

Зависит от:

Identity (org).

Используется:

Orders (позиции заказа);

Inventory (автоматические списания);

Reporting (ABC-анализ, маржа).

8. Тестирование

создание продукта;

создание рецепта;

блокировка добавления ингредиента из другой org;

расчёт суммарного количества ингредиентов для N порций (юнит-тест сервиса).

9. TODO

версии меню (menu_version);

сезонные меню;

разные цены по локациям.