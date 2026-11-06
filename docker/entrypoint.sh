#!/bin/sh
set -e

echo "Esperando a que la base de datos (${DB_HOST:-db}:${DB_PORT:-3306}) esté lista..."

while ! nc -z ${DB_HOST:-db} ${DB_PORT:-3306}; do
  sleep 1
done

echo "Base de datos disponible. Ejecutando migraciones..."
python manage.py migrate --noinput

echo "Recopilando archivos estáticos..."
python manage.py collectstatic --noinput

echo "Iniciando Gunicorn..."
exec gunicorn mysite.wsgi:application \
    --bind 0.0.0.0:8000 \
    --workers 3 \
    --timeout 120

