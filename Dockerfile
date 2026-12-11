FROM python:3.14-slim

WORKDIR /app

ENV UV_NO_DEV=1

RUN pip install uv

COPY pyproject.toml uv.lock ./

RUN uv sync --frozen --no-install-project

COPY src/ ./src/
RUN uv sync --frozen
CMD ["uv", "run", "tennis_scoreboard"]
