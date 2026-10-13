#!/usr/bin/env bash
# Restore the database from a dump made by the backup container.
#   ./scripts/restore.sh backups/keycloak-20261013-020000.dump
set -euo pipefail
cd "$(dirname "$0")/.."

dump=${1:?usage: $0 <path/to/keycloak-*.dump>}
[ -f "$dump" ] || { echo "not found: $dump" >&2; exit 1; }

read -r -p "This REPLACES all current login data with ${dump}. Type 'restore' to continue: " answer
[ "$answer" = "restore" ] || { echo "aborted"; exit 1; }

set -a; . ./.env; set +a

echo "stopping keycloak..."
docker compose stop nginx keycloak-2 keycloak-1

echo "restoring..."
docker compose exec -T postgres psql -U "$POSTGRES_USER" -d postgres -v ON_ERROR_STOP=1 \
  -c "DROP DATABASE IF EXISTS \"$POSTGRES_DB\" WITH (FORCE);" \
  -c "CREATE DATABASE \"$POSTGRES_DB\" OWNER \"$POSTGRES_USER\";"
docker compose exec -T postgres pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" --no-owner < "$dump"

echo "starting keycloak..."
docker compose up -d
echo "done — check with ./scripts/status.sh"
