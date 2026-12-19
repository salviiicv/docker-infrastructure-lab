#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname -- "${BASH_SOURCE[0]}")/.."

umask 077

mkdir -p secrets
chmod 700 secrets

for name in postgres_admin_password postgres_app_password flask_secret_key grafana_admin_password; do
	file="secrets/${name}.txt"

	if [[ -e "$file" || -L "$file" ]]; then
		echo "Skipping existing secret: $name"
		continue
	fi

	(
		set -o noclobber
		python3 -c 'import secrets; print(secrets.token_hex(32))' > "$file"
	)

	chmod 644 "$file"

	echo "Created secret: $name"
done
