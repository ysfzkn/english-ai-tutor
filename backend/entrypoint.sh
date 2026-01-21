#!/bin/bash
set -e

echo "========================================"
echo "  English AI Tutor - Backend Startup"
echo "========================================"

# Wait for database to be ready
echo "[1/3] Waiting for database..."
while ! pg_isready -h "${POSTGRES_HOST:-localhost}" -p "${POSTGRES_PORT:-5432}" -U "${POSTGRES_USER:-postgres}" -q; do
    echo "  Database is not ready. Waiting..."
    sleep 2
done
echo "  Database is ready!"

# Run migrations
echo "[2/3] Running database migrations..."
alembic upgrade head
echo "  Migrations completed!"

# Start the application
echo "[3/3] Starting application server..."
echo "========================================"

exec uvicorn src.api.main:app \
    --host "${HOST:-0.0.0.0}" \
    --port "${PORT:-8000}" \
    --workers "${WORKERS:-1}" \
    "$@"
