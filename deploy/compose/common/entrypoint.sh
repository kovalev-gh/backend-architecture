#!/bin/bash

set -o errexit
set -o pipefail
set -o nounset

# Wait for DB (uses a8t_tools).
python -m a8t_tools.db.wait_for_db

# Run Alembic migrations from the new path
echo "Running Alembic migrations..."
alembic -c alembic.ini upgrade head

echo "Entrypoint init completed."

exec "$@"
