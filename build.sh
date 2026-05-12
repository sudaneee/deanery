#!/usr/bin/env bash
# Render build script — runs before the web service starts

set -o errexit   # exit immediately if any command fails

pip install -r requirements.txt

python manage.py collectstatic --noinput

python manage.py migrate

# Seed initial data (safe to run multiple times — uses update_or_create)
python manage.py seed_data
