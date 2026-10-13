#!/usr/bin/env python3
"""Bulk-import users from a CSV file into the "ktc" realm.

CSV header (UTF-8, Thai names are fine):
    username,first_name,last_name,email,group,password

  group     students | teachers | staff   (optional)
  password  initial password; the user must change it on first login.
            Leave empty to create the account without a password.

Users that already exist are skipped, so the script is safe to re-run.

    python3 scripts/import-users.py users.csv \
        --url https://sso.ktc.ac.th --admin temp-admin --password '...'

Run it from a machine inside ADMIN_ALLOW_CIDR (or on the server itself);
add --insecure when testing with a self-signed certificate.
"""

import argparse
import csv
import json
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request

REALM = "ktc"
VALID_GROUPS = {"students", "teachers", "staff"}


def request(url, ctx, data=None, token=None, form=False):
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if data is not None:
        if form:
            data = urllib.parse.urlencode(data).encode()
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        else:
            data = json.dumps(data).encode()
            headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, context=ctx, timeout=300) as resp:
        return json.loads(resp.read() or b"null")


def get_token(base, admin, password, ctx):
    return request(
        f"{base}/realms/master/protocol/openid-connect/token",
        ctx,
        data={"grant_type": "password", "client_id": "admin-cli",
              "username": admin, "password": password},
        form=True,
    )["access_token"]


def to_representation(row, line):
    username = row["username"].strip().lower()
    if not username:
        raise ValueError(f"line {line}: empty username")
    user = {
        "username": username,
        "enabled": True,
        "firstName": row.get("first_name", "").strip(),
        "lastName": row.get("last_name", "").strip(),
    }
    email = row.get("email", "").strip()
    if email:
        user["email"] = email
        user["emailVerified"] = True
    group = row.get("group", "").strip()
    if group:
        if group not in VALID_GROUPS:
            raise ValueError(f"line {line}: unknown group {group!r}")
        user["groups"] = [f"/{group}"]
    password = row.get("password", "")
    if password:
        user["credentials"] = [{"type": "password", "value": password, "temporary": True}]
        user["requiredActions"] = ["UPDATE_PASSWORD"]
    return user


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("csv")
    p.add_argument("--url", required=True, help="e.g. https://sso.ktc.ac.th")
    p.add_argument("--admin", required=True)
    p.add_argument("--password", required=True)
    p.add_argument("--batch", type=int, default=200)
    p.add_argument("--insecure", action="store_true", help="skip TLS verification (self-signed test certs)")
    args = p.parse_args()

    ctx = ssl._create_unverified_context() if args.insecure else ssl.create_default_context()
    base = args.url.rstrip("/")

    with open(args.csv, newline="", encoding="utf-8-sig") as f:
        users = [to_representation(row, i) for i, row in enumerate(csv.DictReader(f), start=2)]
    print(f"{len(users)} users read from {args.csv}")

    added = skipped = 0
    for start in range(0, len(users), args.batch):
        batch = users[start:start + args.batch]
        # Admin tokens are short-lived, so take a fresh one per batch.
        token = get_token(base, args.admin, args.password, ctx)
        try:
            result = request(
                f"{base}/admin/realms/{REALM}/partialImport",
                ctx,
                data={"ifResourceExists": "SKIP", "users": batch},
                token=token,
            )
        except urllib.error.HTTPError as e:
            sys.exit(f"batch starting at user {start + 1} failed: HTTP {e.code} {e.read().decode()[:500]}")
        added += result.get("added", 0)
        skipped += result.get("skipped", 0)
        print(f"  {start + len(batch)}/{len(users)}  added={added} skipped={skipped}")

    print(f"done: added {added}, skipped (already existed) {skipped}")


if __name__ == "__main__":
    main()
