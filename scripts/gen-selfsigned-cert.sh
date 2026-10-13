#!/usr/bin/env bash
# Self-signed certificate for testing only. In production put the college's
# real certificate in nginx/certs/fullchain.pem and nginx/certs/privkey.pem.
set -euo pipefail
cd "$(dirname "$0")/.."

host=$(grep '^AUTH_HOSTNAME=' .env | cut -d= -f2)
openssl req -x509 -nodes -newkey rsa:2048 -days 365 \
  -subj "/CN=${host}" -addext "subjectAltName=DNS:${host}" \
  -keyout nginx/certs/privkey.pem -out nginx/certs/fullchain.pem
echo "self-signed certificate written for ${host}"
