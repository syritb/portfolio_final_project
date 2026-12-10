#!/usr/bin/env bash
# Render build script.
# The site's content lives in portfolio/fixtures/content.json (exported from
# your local admin). Each build creates a fresh SQLite database and loads it,
# so the live site always matches what you last exported and pushed.
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate --no-input

if [ -f portfolio/fixtures/content.json ]; then
  python manage.py loaddata portfolio/fixtures/content.json
else
  python manage.py seed_portfolio
fi

# Admin login on the live site (optional): set DJANGO_SUPERUSER_USERNAME,
# DJANGO_SUPERUSER_PASSWORD and DJANGO_SUPERUSER_EMAIL in Render's Environment tab.
if [ -n "$DJANGO_SUPERUSER_USERNAME" ]; then
  python manage.py createsuperuser --noinput || true
fi
