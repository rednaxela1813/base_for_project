# Dockerfile
# Базовый образ с Python
FROM python:3.13-slim AS base

# Отключаем создание .pyc и включаем "прямой" вывод в stdout/stderr
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Рабочая директория внутри контейнера
WORKDIR /app

# Устанавливаем системные зависимости для psycopg2 и сборки
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Копируем зависимости
COPY requirements.txt .

# Обновляем pip и ставим зависимости
RUN pip install --upgrade pip && pip install -r requirements.txt

# Копируем весь проект в контейнер
COPY . .

# По умолчанию будем запускать gunicorn (подойдёт для продакшена).
# В docker-compose для разработки мы эту команду переопределим на runserver.
CMD ["gunicorn", "core.wsgi:application", "--bind", "0.0.0.0:8000"]
