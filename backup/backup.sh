#!/bin/sh
# Dump the Keycloak database every BACKUP_INTERVAL_SECONDS and delete dumps
# older than BACKUP_KEEP_DAYS. Runs forever inside the `backup` container.
set -u

mkdir -p /backups

# Give Keycloak time to create/upgrade its schema before the first dump.
sleep "${BACKUP_FIRST_DELAY_SECONDS:-300}"

while true; do
  stamp=$(date +%Y%m%d-%H%M%S)
  file="/backups/keycloak-${stamp}.dump"
  if pg_dump -Fc -f "${file}.partial"; then
    mv "${file}.partial" "${file}"
    echo "$(date -Iseconds) backup ok: ${file} ($(du -h "${file}" | cut -f1))"
  else
    rm -f "${file}.partial"
    echo "$(date -Iseconds) backup FAILED" >&2
  fi

  find /backups -name 'keycloak-*.dump' -mtime +"${BACKUP_KEEP_DAYS}" -print -delete

  sleep "${BACKUP_INTERVAL_SECONDS}"
done
