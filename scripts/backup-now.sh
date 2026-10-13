#!/usr/bin/env bash
# Take an immediate database backup (e.g. before an upgrade).
set -euo pipefail
cd "$(dirname "$0")/.."

file="keycloak-$(date +%Y%m%d-%H%M%S)-manual.dump"
docker compose exec -T backup sh -c "pg_dump -Fc -f /backups/${file}"
echo "backup written: $(grep '^BACKUP_DIR=' .env | cut -d= -f2)/${file}"
