#!/usr/bin/env bash
# Container startup:
#   1. wait for the database to accept connections
#   2. create tables
#   3. train the model on first boot (if no artifact exists)
#   4. seed sample incidents (only if the table is empty)
#   5. hand off to gunicorn
set -e

echo "[entrypoint] Waiting for the database..."
python manage.py wait-db --timeout "${DB_WAIT_TIMEOUT:-90}"

echo "[entrypoint] Creating database tables..."
python manage.py init-db

echo "[entrypoint] Ensuring the model artifact exists (trains on first boot)..."
python manage.py ensure-model

echo "[entrypoint] Seeding sample incidents (only if the table is empty)..."
python manage.py seed

echo "[entrypoint] Starting gunicorn on 0.0.0.0:8002..."
exec gunicorn \
    --workers "${GUNICORN_WORKERS:-2}" \
    --threads "${GUNICORN_THREADS:-2}" \
    --timeout 120 \
    --bind 0.0.0.0:8002 \
    wsgi:app
