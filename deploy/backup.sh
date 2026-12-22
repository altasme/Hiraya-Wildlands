#!/bin/sh
# Database backup (D-ENG-069). Run from the host's scheduler (see documentation/runbooks/staging_host.md), in the directory that holds compose.yaml and .env.
#   deploy/backup.sh [backup-dir] [keep-days]      default ./backups, 14 days
# Writes a custom-format pg_dump (compressed, restorable with deploy/restore.sh), checks that it can be read back, and deletes dumps older than keep-days.
# The dump holds owner-level data (accounts, hashed passwords, ledgers): keep the directory private and copy it off the host as well.
set -eu
dir="${1:-./backups}"; keep="${2:-14}"
umask 077
mkdir -p "$dir"
f="$dir/hiraya-$(date -u +%Y%m%dT%H%M%SZ).dump"
docker compose exec -T postgres sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc' > "$f.part"
docker compose exec -T postgres pg_restore -l < "$f.part" > /dev/null          # a dump that cannot be listed is not a backup
mv "$f.part" "$f"
find "$dir" -name 'hiraya-*.dump' -mtime +"$keep" -delete
echo "backup: $f ($(wc -c < "$f") bytes)"
