#!/bin/sh
set -e

echo "=== Запуск миграций ==="
alembic upgrade head

echo "=== Запуск сервера ==="
exec uvicorn main:app --host 0.0.0.0 --port 8000