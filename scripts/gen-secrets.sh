#!/usr/bin/env bash
# Replace every "change-me-..." value in .env with a random secret.
set -euo pipefail
cd "$(dirname "$0")/.."

[ -f .env ] || cp .env.example .env

for key in POSTGRES_PASSWORD KC_BOOTSTRAP_ADMIN_PASSWORD CMS_CLIENT_SECRET; do
  if grep -q "^${key}=change-me" .env; then
    value=$(openssl rand -base64 36 | tr -dc 'A-Za-z0-9' | head -c 32)
    sed -i.bak "s|^${key}=.*|${key}=${value}|" .env
    echo "generated ${key}"
  fi
done
rm -f .env.bak
chmod 600 .env
echo "done — secrets are in .env (keep this file safe, it is not committed)"
