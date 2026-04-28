#!/usr/bin/env sh
set -e

echo "[entrypoint] Running migrations..."
uv run alembic upgrade head

echo "[entrypoint] Starting mock-crm on :${PORT:-8000}..."
exec uv run uvicorn mock_crm.main:build_app --factory --host 0.0.0.0 --port "${PORT:-8000}"
