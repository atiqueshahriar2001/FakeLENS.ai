<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
# syntax=docker/dockerfile:1

ARG PYTHON_VERSION=3.15-slim

<<<<<<< HEAD
=======
# ============================================================
# BUILDER STAGE
# ============================================================
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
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

<<<<<<< HEAD
COPY backend/requirements.txt ./requirements.txt

=======
# Install dependencies
COPY backend/requirements.txt ./requirements.txt

# Build dependency wheels with persistent cache
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
RUN --mount=type=cache,target=/root/.cache/pip \
    pip wheel \
    --prefer-binary \
    --only-binary=torch \
    --extra-index-url https://download.pytorch.org/whl/cpu \
    --wheel-dir=/app/wheels \
    -r requirements.txt

<<<<<<< HEAD
=======

# ============================================================
# RUNTIME STAGE
# ============================================================
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
FROM python:${PYTHON_VERSION} AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    DJANGO_SETTINGS_MODULE=config.settings \
    PORT=8000

WORKDIR /app

<<<<<<< HEAD
=======
# Runtime dependencies and non-root user
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
RUN apt-get update && apt-get install --no-install-recommends -y \
    libpq5 \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/* \
    && adduser --disabled-password --gecos "" fakelens

<<<<<<< HEAD
=======
# Install wheels offline
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
COPY --from=builder /app/wheels /app/wheels
COPY --from=builder /app/requirements.txt ./requirements.txt

RUN pip install \
    --no-cache-dir \
    --no-index \
    --find-links=/app/wheels \
    -r requirements.txt \
    && rm -rf /app/wheels

<<<<<<< HEAD
COPY --chown=fakelens:fakelens backend/ /app/

=======

# ============================================================
# APPLICATION
# ============================================================

# IMPORTANT:
# Build context = FakeLENS root
# Django source = backend/
COPY --chown=fakelens:fakelens backend/ /app/

# Collect static files
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
RUN python manage.py collectstatic --noinput --clear \
    && chown -R fakelens:fakelens /app

USER fakelens

EXPOSE 8000

ENTRYPOINT ["sh", "/app/docker-entrypoint.sh"]

<<<<<<< HEAD
CMD ["sh", "-c", "exec gunicorn config.wsgi:application --bind 0.0.0.0:${PORT:-8000} --workers 2 --threads 2 --access-logfile - --error-logfile -"]
=======
CMD ["gunicorn", "config.wsgi:application", \
     "--bind", "0.0.0.0:8000", \
     "--workers", "2", \
     "--threads", "2", \
     "--access-logfile", "-", \
     "--error-logfile", "-"]
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
