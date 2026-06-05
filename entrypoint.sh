#!/bin/sh

set -e

python manage.py migrate --noinput
python manage.py seed_data --noinput 2>/dev/null || true

exec "$@"