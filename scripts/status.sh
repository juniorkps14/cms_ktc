#!/usr/bin/env bash
# One-screen health overview of the stack.
set -uo pipefail
cd "$(dirname "$0")/.."

backup_dir=$(grep '^BACKUP_DIR=' .env 2>/dev/null | cut -d= -f2)

echo "== Containers =="
docker compose ps --format 'table {{.Service}}\t{{.Status}}'
echo
echo "== Latest backups (${backup_dir:-./backups}) =="
ls -lht "${backup_dir:-./backups}"/*.dump 2>/dev/null | head -3 || echo "none yet"
echo
echo "== Resource usage =="
docker stats --no-stream --format 'table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}' \
  $(docker compose ps -q)
