FROM python:3.11-slim

ENV POETRY_VERSION=1.8.3 \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
  && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir "poetry==${POETRY_VERSION}"

WORKDIR /app

COPY pyproject.toml ./

RUN poetry config virtualenvs.create false \
  && poetry install --no-root --only main --no-interaction --no-ansi

COPY flowmind ./flowmind

EXPOSE 8000

CMD ["poetry", "run", "gunicorn", "flowmind.backend.app:create_app", "-b", "0.0.0.0:8000", "--worker-class", "gevent", "--workers", "2"]

