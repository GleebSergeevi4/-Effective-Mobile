#!/bin/bash

while ! pg_isready -h db -p 5432 -U myuser; do
  echo "DB not ready yet, waiting..."
  sleep 3
done

echo "Database ready! Running migrations..."

if ! alembic current; then
    alembic upgrade head
    
    python init_db.py || echo "Warning: Failed to initialize data"
else
    alembic upgrade head
fi

exec "$@"