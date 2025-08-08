#!/bin/bash

# Wait for PostgreSQL to be ready
echo "Waiting for PostgreSQL to be ready..."
while ! pg_isready -h postgres -p 5432 -U postgres; do
    sleep 2
done
echo "PostgreSQL is ready!"

# Enable pgvector extension (commented out for testing)
# echo "Enabling pgvector extension..."
# PGPASSWORD=password psql -h postgres -U postgres -d nvidia_partner_db -c "CREATE EXTENSION IF NOT EXISTS vector;"

# Run database migrations
echo "Running database migrations..."
alembic upgrade head

# Start the application
echo "Starting NVIDIA Partner Database Server..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
