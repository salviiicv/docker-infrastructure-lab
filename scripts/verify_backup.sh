#!/usr/bin/env bash

set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
PROJECT_DIR="$(cd -- "$SCRIPT_DIR/.." && pwd -P)"

cd "$PROJECT_DIR" || exit 1

if [[ $# -ne 1 ]]; then
	echo "Usage: $0 <backup_filename>" >&2
	exit 1
fi

BACKUP_NAME="$1"

if [[ ! "$BACKUP_NAME" =~ ^inventory-[0-9]{8}T[0-9]{6}Z-[a-zA-Z0-9]{6}\.dump$ ]]; then
	echo "Error: Invalid backup filename." >&2
	exit 1
fi

BACKUP_DIR="$PROJECT_DIR/backups"
BACKUP_FILE="$BACKUP_DIR/$BACKUP_NAME"
CHECKSUM_FILE="${BACKUP_FILE}.sha256"

if [[ -L "$BACKUP_DIR" || ! -d "$BACKUP_DIR" || ! -O "$BACKUP_DIR" ]]; then
	echo "Error: Invalid backup directory." >&2
	exit 1
fi

if [[ $(stat -c '%a' -- "$BACKUP_DIR") != "700" ]]; then
	echo "Error: Insecure backup directory permissions." >&2
	exit 1
fi

exec 9< "$BACKUP_DIR"

if ! flock -n -x 9; then
	echo "Error: Another backup operation is running." >&2
	exit 1
fi

for file in "$BACKUP_FILE" "$CHECKSUM_FILE"; do
	if [[ -L "$file" || ! -f "$file" || ! -O "$file" || ! -s "$file" ]]; then
		echo "Error: Invalid backup or checksum file." >&2
		exit 1
	fi

	if [[ $(stat -c '%a' -- "$file") != "600" ]]; then
		echo "Error: Insecure file permissions." >&2
		exit 1
	fi
done

read -r EXPECTED_DIGEST STORED_NAME < "$CHECKSUM_FILE"

if [[ ! "$EXPECTED_DIGEST" =~ ^[0-9a-f]{64}$ || "$STORED_NAME" != "$BACKUP_NAME" ]]; then
	echo "Error: Invalid checksum format." >&2
	exit 1
fi

DIGEST=$(sha256sum < "$BACKUP_FILE")

if [[ "${DIGEST%% *}" != "$EXPECTED_DIGEST" ]]; then
	echo "Error: Backup checksum mismatch." >&2
	exit 1
fi

echo "Backup integrity verified."

RESTORE_DB="inventory_verify_$(date +%s)_$$"

echo "Creating temporary database: $RESTORE_DB"

sudo docker compose exec -T db sh -c \
	'createdb -U "$POSTGRES_USER" -T template0 "$1"' \
	sh "$RESTORE_DB"

cleanup_restore() {
	sudo docker compose exec -T db sh -c \
	'dropdb -U "$POSTGRES_USER" --if-exists "$1"' \
	sh "$RESTORE_DB"
}

trap cleanup_restore EXIT

echo "Restoring backup..."

# Redirection must run as the current user.
# shellcheck disable=SC2024
cat -- "$BACKUP_FILE" | sudo docker compose exec -T db sh -c \
	'pg_restore -U "$POSTGRES_USER" -d "$1" --exit-on-error --single-transaction' \
	sh "$RESTORE_DB"

DEVICE_COUNT=$(sudo docker compose exec -T db sh -c \
	'psql -X -At -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$1" -c "SELECT COUNT(*) FROM public.devices;"' \
	sh "$RESTORE_DB")

if [[ ! "$DEVICE_COUNT" =~ ^[0-9]+$ ]]; then
	echo "Error: Restored inventory validation failed." >&2
	exit 1
fi

echo "Restored inventory records: $DEVICE_COUNT"

echo "Backup restoration completed successfully."
