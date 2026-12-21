#!/bin/sh
# Runs once, when the postgres data directory is first created (docker-entrypoint-initdb.d).
# Creates the hiraya_app LOGIN role. Migration 0004 grants it privileges and tolerates it existing.
# The password comes from the environment (HIRAYA_APP_PASSWORD), never from the repository.
set -eu
: "${HIRAYA_APP_PASSWORD:?HIRAYA_APP_PASSWORD must be set}"
psql -v ON_ERROR_STOP=1 -v app_password="$HIRAYA_APP_PASSWORD" --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<'SQL'
CREATE ROLE hiraya_app LOGIN PASSWORD :'app_password';
SQL
