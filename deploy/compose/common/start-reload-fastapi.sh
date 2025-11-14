#! /usr/bin/env sh

set -e

# Путь модуля по умолчанию должен соответствовать структуре проекта
DEFAULT_MODULE_NAME=app.core.fastapi

# Если MODULE_NAME не передали через окружение — берем дефолт
MODULE_NAME=${MODULE_NAME:-$DEFAULT_MODULE_NAME}

# Название переменной ASGI в модуле (у тебя fastapi_app)
VARIABLE_NAME=${VARIABLE_NAME:-fastapi_app}

# Полный путь до ASGI приложения
export APP_MODULE="${MODULE_NAME}:${VARIABLE_NAME}"

HOST=${HOST:-0.0.0.0}
PORT=${PORT:-800}
LOG_LEVEL=${LOG_LEVEL:-info}

# prestart.sh (опционально)
PRE_START_PATH=${PRE_START_PATH:-/app/prestart.sh}
echo "Checking for script in $PRE_START_PATH"

if [ -f "$PRE_START_PATH" ]; then
    echo "Running script $PRE_START_PATH"
    . "$PRE_START_PATH"
else
    echo "There is no script $PRE_START_PATH"
fi

# Запуск Uvicorn с autoreload
echo "Starting Uvicorn with APP_MODULE=$APP_MODULE"
exec uvicorn --reload --host "$HOST" --port "$PORT" --log-level "$LOG_LEVEL" "$APP_MODULE"
