<<<<<<< HEAD
=======
#!/bin/sh
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
set -e

echo "Running database migrations..."
python manage.py migrate --noinput

exec "$@"
