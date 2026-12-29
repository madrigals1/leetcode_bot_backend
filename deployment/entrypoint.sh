#!/bin/sh

python3 manage.py migrate --skip-checks
exec gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 2 --timeout 120
