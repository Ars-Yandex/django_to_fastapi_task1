#!/bin/sh
set -e

echo "=== Ожидание запуска PostgreSQL ==="

python - << END
import socket
import time
import sys

host = "${DB_HOST}"
port = int("${DB_PORT}")

while True:
    try:
        with socket.create_connection((host, port), timeout=1):
            print("База данных доступна")
            sys.exit(0)
    except OSError:
        print("База данных еще не готова, ждем 1 секунду...")
        time.sleep(1)
END

echo "=== Автоматический запуск Alembic миграций ==="
alembic upgrade head

echo "=== Запуск веб-сервера ==="
exec uvicorn main:app --host 0.0.0.0 --port 8000