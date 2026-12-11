
# syntax=docker/dockerfile:1

ARG PYTHON_VERSION=3.15-slim

# ============================================================
# BUILDER STAGE
# ============================================================
FROM python:${PYTHON_VERSION} AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

RUN apt-get update && apt-get install --no-install-recommends -y \
    build-essential \
    libpq-dev \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

# Install dependencies
COPY backend/requirements.txt ./requirements.txt

# Build dependency wheels with persistent cache
RUN --mount=type=cache,target=/root/.cache/pip \
    pip wheel \
    --prefer-binary \
    --only-binary=torch \
    --extra-index-url https://download.pytorch.org/whl/cpu \
    --wheel-dir=/app/wheels \
    -r requirements.txt


# ============================================================
# RUNTIME STAGE
# ============================================================
FROM python:${PYTHON_VERSION} AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    DJANGO_SETTINGS_MODULE=config.settings \
    PORT=8000

WORKDIR /app

# Runtime dependencies and non-root user
RUN apt-get update && apt-get install --no-install-recommends -y \
    libpq5 \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/* \
    && adduser --disabled-password --gecos "" fakelens

# Install wheels offline
COPY --from=builder /app/wheels /app/wheels
COPY --from=builder /app/requirements.txt ./requirements.txt

RUN pip install \
    --no-cache-dir \
    --no-index \
    --find-links=/app/wheels \
    -r requirements.txt \
    && rm -rf /app/wheels


# ============================================================
# APPLICATION
# ============================================================

# IMPORTANT:
# Build context = FakeLENS root
# Django source = backend/
COPY --chown=fakelens:fakelens backend/ /app/

# Collect static files
RUN python manage.py collectstatic --noinput --clear \
    && chown -R fakelens:fakelens /app

USER fakelens

EXPOSE 8000

ENTRYPOINT ["sh", "/app/docker-entrypoint.sh"]

CMD ["gunicorn", "config.wsgi:application", \
     "--bind", "0.0.0.0:8000", \
     "--workers", "2", \
     "--threads", "2", \
     "--access-logfile", "-", \
     "--error-logfile", "-"]
