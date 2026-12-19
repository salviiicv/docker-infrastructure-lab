#!/usr/bin/env bash

set -euo pipefail

if [[ "${GITHUB_ACTIONS:-}" != "true" || -z "${GITHUB_ENV:-}" ]]; then
	echo "Error: This script is intended for GitHub Actions." >&2
	exit 1
fi

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
PROJECT_DIR="$(cd -- "$SCRIPT_DIR/.." && pwd -P)"

cd "$PROJECT_DIR"

umask 077

for path in .env secrets certs backups; do
	if [[ -e "$path" || -L "$path" ]]; then
		echo "Error: Existing local data detected: $path" >&2
		exit 1
	fi
done

cp .env.example .env
chmod 600 .env

mkdir -m 700 certs backups

./scripts/generate_secrets.sh

TEST_INVENTORY_PASSWORD=$(python3 -c 'import secrets; print(secrets.token_hex(24))')

export TEST_INVENTORY_PASSWORD

printf '::add-mask::%s\n' "$TEST_INVENTORY_PASSWORD"

python3 -c '
import os
from werkzeug.security import generate_password_hash

print(generate_password_hash(
	os.environ["TEST_INVENTORY_PASSWORD"],
	method="scrypt:32768:8:3"
))
' > /secrets/inventory_password_hash.txt

chmod 644 secrets/inventory_password_hash.txt

printf 'TEST_INVENTORY_PASSWORD=%s\n' \
	"$TEST_INVENTORY_PASSWORD" >> "$GITHUB_ENV"

unset TEST_INVENTORY_PASSWORD

openssl req -new -x509 -newkey rsa:3072 -noenc \
	-keyout certs/ca.key \
	-out certs/ca.crt \
	-sha256 \
	-days 2 \
	-subj "/CN=Docker Infrastructure Lab CI Root CA" \
	-addext "basicConstraints=critical,CA:TRUE,pathlen:0" \
	-addext "keyUsage=critical,keyCertSign,cRLSign"

openssl req -new -newkey rsa:2048 -noenc \
	-keyout certs/server.key \
	-out certs/server.csr \
	-subj "/CN=localhost"

openssl x509 -req \
	-in certs/server.csr \
	-CA certs/ca.crt \
	-CAkey certs/ca.key \
	-CAcreateserial \
	-out certs/server.crt \
	-days 1 \
	-sha256 \
	-extfile nginx/tls/server.ext \
	-extensions server_cert

chmod 644 certs/ca.crt certs/server.crt
sudo chgrp 101 certs/server.key
chmod 640 certs/server.key

openssl verify -CAfile certs/ca.crt \
	-purpose sslserver \
	-verify_hostname localhost \
	certs/server.crt

rm -- certs/ca.key

echo "CI environment prepared successfully."
