#!/bin/sh
set -e

echo "Waiting for PostgreSQL at ${DB_HOST:-db}:${DB_PORT:-5432}..."
until python -c "
import os, sys
import psycopg
try:
    conn = psycopg.connect(os.environ['DATABASE_URL'])
    conn.close()
except Exception as exc:
    sys.stderr.write(str(exc) + '\n')
    sys.exit(1)
" > /dev/null 2>&1; do
  sleep 2
done
echo "PostgreSQL is ready."

echo "Running database migrations..."
python manage.py migrate --noinput

exec "$@"
