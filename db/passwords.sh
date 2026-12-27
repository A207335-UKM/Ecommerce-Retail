#!/usr/bin/env bash
set -e
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" -v eng="$ENGINEER_PASSWORD" -v ana="$ANALYST_PASSWORD" <<'SQL'
ALTER ROLE engineer PASSWORD :'eng';
ALTER ROLE analyst PASSWORD :'ana';
SQL
