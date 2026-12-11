# syntax=docker/dockerfile:1

ARG PYTHON_VERSION=3.11-slim

# ---------------------------------------------------------------
# Builder stage: install Python dependencies into wheels
# ---------------------------------------------------------------
FROM python:${PYTHON_VERSION} AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# System packages needed to compile psycopg and ML wheel dependencies
RUN apt-get update && apt-get install --no-install-recommends -y \
    build-essential \
    libpq-dev \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip wheel --no-cache-dir --wheel-dir /app/wheels -r requirements.txt

# ---------------------------------------------------------------
# Runtime stage: lean image with only runtime dependencies
# ---------------------------------------------------------------
FROM python:${PYTHON_VERSION} AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DJANGO_SETTINGS_MODULE=config.settings \
    PORT=8000

WORKDIR /app

# Runtime system packages: libpq5 for psycopg, libgomp1 for torch
RUN apt-get update && apt-get install --no-install-recommends -y \
    libpq5 \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/* \
    && adduser --disabled-password --gecos "" fakelens

COPY --from=builder /app/wheels /app/wheels
COPY requirements.txt .
RUN pip install --no-cache-dir --no-index --find-links=/app/wheels -r requirements.txt

# Application code
COPY --chown=fakelens:fakelens . .

# Collect static files once at build time (WhiteNoise compressed storage)
RUN python manage.py collectstatic --noinput --clear

USER fakelens

EXPOSE 8000

ENTRYPOINT ["sh", "/app/docker-entrypoint.sh"]
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "2", "--threads", "2", "--access-logfile", "-", "--error-logfile", "-"]
