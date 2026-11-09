#!/usr/bin/env bash
# Nightly logical backup (cron on the VPS). Keeps 14 days.
set -euo pipefail
OUT=${BACKUP_DIR:-/var/backups/unmapped}
mkdir -p "$OUT"
docker compose exec -T db pg_dump -U unmapped -Fc unmapped > "$OUT/unmapped-$(date +%F).dump"
find "$OUT" -name '*.dump' -mtime +14 -delete
