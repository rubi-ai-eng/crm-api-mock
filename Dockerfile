FROM python:3.11-slim AS base

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_COMPILE_BYTECODE=1 \
    UV_PROJECT_ENVIRONMENT=/app/.venv

# uv (https://docs.astral.sh/uv/guides/integration/docker/)
COPY --from=ghcr.io/astral-sh/uv:0.5 /uv /usr/local/bin/uv

WORKDIR /app

# Layer 1: deps only (cached)
COPY pyproject.toml uv.lock ./
COPY README.md ./
RUN uv sync --frozen --no-install-project --no-dev

# Layer 2: source
COPY src/ src/
COPY alembic/ alembic/
COPY alembic.ini ./
COPY entrypoint.sh ./

RUN uv sync --frozen --no-dev

RUN mkdir -p /data

EXPOSE 8000

ENTRYPOINT ["./entrypoint.sh"]
