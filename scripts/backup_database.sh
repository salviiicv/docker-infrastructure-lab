#!/usr/bin/env bash

set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
PROJECT_DIR="$(cd -- "$SCRIPT_DIR/.." && pwd -P)"

cd "$PROJECT_DIR"

umask 077

BACKUP_DIR="$PROJECT_DIR/backups"
TIMESTAMP=$(date -u +"%Y%m%dT%H%M%SZ")

if [[ -L "$BACKUP_DIR" ]]; then
	echo "Error: Backup directory cannot be a symbolic link." >&2
	exit 1
fi

mkdir -p -- "$BACKUP_DIR"

if [[ ! -O "$BACKUP_DIR" ]]; then
	echo "Error: Invalid backup directory owner." >&2
	exit 1
fi

chmod 700 -- "$BACKUP_DIR"

exec 9< "$BACKUP_DIR"

if ! flock -n -x 9; then
	echo "Error: Another backup operation is running." >&2
	exit 1
fi

TEMP_FILE=$(mktemp "$BACKUP_DIR/inventory-${TIMESTAMP}-XXXXXX.tmp")
BACKUP_FILE="${TEMP_FILE%.tmp}.dump"

trap 'rm -f -- "$TEMP_FILE"' EXIT

echo "Creating PostgreSQL backup..."

# Redirection must run as the current user.
# shellcheck disable=SC2024

if ! sudo docker compose exec -T db sh -c \
	'pg_dump -Fc -U "$POSTGRES_USER" -d "$POSTGRES_DB"' \
	> "$TEMP_FILE"; then
	echo "Error: Database backup failed." >&2
	exit 1
fi

if [[ ! -s "$TEMP_FILE" ]]; then
	echo "Error: Backup file is empty." >&2
	exit 1
fi

# Redirection must run as the current user.
# shellcheck disable=SC2024

if ! sudo docker compose exec -T db pg_restore --list \
	< "$TEMP_FILE" > /dev/null; then
	echo "Error: Backup archive validation failed." >&2
	exit 1
fi

CHECKSUM_TEMP=$(mktemp "$BACKUP_DIR/.checksum-XXXXXX.tmp")
CHECKSUM_FILE="${BACKUP_FILE}.sha256"

trap 'rm -f -- "$TEMP_FILE" "$CHECKSUM_TEMP"' EXIT

DIGEST=$(sha256sum < "$TEMP_FILE")

printf '%s  %s\n' \
	"${DIGEST%% *}" \
	"${BACKUP_FILE##*/}" > "$CHECKSUM_TEMP"

if [[ ! -s "$CHECKSUM_TEMP" ]]; then
	echo "Error: Checksum file is empty." >&2
	exit 1
fi

ln -T -- "$TEMP_FILE" "$BACKUP_FILE"

if ! ln -T -- "$CHECKSUM_TEMP" "$CHECKSUM_FILE"; then
	rm -f -- "$BACKUP_FILE"
	echo "Error: Checksum creation failed."
	exit 1
fi

echo "Backup completed successfully."
echo "Location: $BACKUP_FILE"
