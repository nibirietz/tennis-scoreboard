FROM python:3.14-slim

WORKDIR /app

ENV UV_NO_DEV=1 \
    PATH="/app/.venv/bin:$PATH"

COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project

COPY README.md alembic.ini ./
COPY alembic/ ./alembic/
COPY src/ ./src/
RUN uv sync --frozen

EXPOSE 8080

CMD ["tennis-scoreboard"]
