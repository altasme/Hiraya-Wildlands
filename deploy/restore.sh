#!/bin/sh
# Restores a backup (D-ENG-069). Usage: deploy/restore.sh <dump-file> --yes
# REPLACES the whole database. It stops api and realtime, drops and recreates the database from the dump, then starts them again.
set -eu
f="${1:?usage: restore.sh <dump-file> --yes}"
[ "${2:-}" = "--yes" ] || { echo "restore: this replaces the whole database; add --yes to confirm" >&2; exit 1; }
[ -s "$f" ] || { echo "restore: $f is empty or missing" >&2; exit 1; }
docker compose stop api realtime
docker compose exec -T postgres sh -c 'psql -U "$POSTGRES_USER" -d postgres -v ON_ERROR_STOP=1 -c "DROP DATABASE IF EXISTS \"$POSTGRES_DB\" WITH (FORCE)" -c "CREATE DATABASE \"$POSTGRES_DB\""'
docker compose exec -T postgres sh -c 'pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" --exit-on-error' < "$f"
docker compose up -d api realtime
echo "restore: done from $f"
