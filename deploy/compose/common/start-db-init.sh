#!/bin/bash

set -o errexit
set -o pipefail
set -o nounset

echo "DB init: waiting for PostgreSQL..."
sleep 5

# Переходим в каталог с кодом
cd /src

echo "DB init: current dir: $(pwd)"

# Проверим, что alembic.ini реально есть
if [ ! -f alembic.ini ]; then
  echo "ERROR: alembic.ini не найден по пути src/alembic.ini"
  echo "Содержимое src:"
  ls -R . || true
  exit 1
fi

echo "Running Alembic migrations using src/alembic.ini..."
alembic -c alembic.ini upgrade head

echo "DB init completed."
