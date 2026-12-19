#!/usr/bin/env bash

set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
PROJECT_DIR="$(cd -- "$SCRIPT_DIR/.." && pwd -P)"

BACKUP_DIR="$PROJECT_DIR/backups"
RETENTION_DAYS="${BACKUP_RETENTION_DAYS:-30}"

if [[ $# -gt 1 ]]; then
	echo "Usage: $0 [--preview|--cleanup]" >&2
	exit 1
fi

MODE="${1:---preview}"

case "$MODE" in
	--preview|--cleanup)
		;;
	*)
		echo "Error: Invalid retention mode." >&2
		exit 1
		;;
esac

if [[ ! "$RETENTION_DAYS" =~ ^[1-9][0-9]{0,3}$ ]] || (( RETENTION_DAYS > 3650 )); then
	echo "Error: Invalid retention period." >&2
	exit 1
fi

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

is_valid_backup() {
	local file="$1"
	local checksum="${file}.sha256"
	local filename="${file##*/}"
	local candidate line expected digest

	if [[ ! "$filename" =~ ^inventory-[0-9]{8}T[0-9]{6}Z-[a-zA-Z0-9]{6}\.dump$ ]]; then
		return 1
	fi

	for candidate in "$file" "$checksum"; do
		if [[ -L "$candidate" || ! -f "$candidate" || ! -O "$candidate" || ! -s "$candidate" ]]; then
			return 1
		fi

		if [[ $(stat -c '%a' -- "$candidate") != "600" ]]; then
			return 1
		fi
	done

	line=$(cat -- "$checksum") || return 1
	expected="${line%% *}"

	if [[ ! "$expected" =~ ^[0-9a-f]{64}$ || "$line" != "$expected  $filename" ]]; then
		return 1
	fi

	digest=$(sha256sum -- "$file") || return 1

	[[ "${digest%% *}" == "$expected" ]]
}

shopt -s nullglob

VALID_BACKUPS=()
LATEST_BACKUP=""
LATEST_MTIME=-1

for file in "$BACKUP_DIR"/inventory-*.dump; do
	if ! is_valid_backup "$file"; then
		echo "Skipping invalid backup: ${file##*/}"
		continue
	fi

	VALID_BACKUPS+=("$file")

	modified=$(stat -c '%Y' -- "$file")

	if (( modified >= LATEST_MTIME )); then
		LATEST_BACKUP="$file"
		LATEST_MTIME="$modified"
	fi
done

if [[ -z "$LATEST_BACKUP" ]]; then
	echo "No valid backups found."
	exit 0
fi

echo "Retention period: $RETENTION_DAYS days"
echo "Valid backups: ${#VALID_BACKUPS[@]}"
echo "Protected backup: ${LATEST_BACKUP##*/}"

CURRENT_TIME=$(date +%s)
MIN_AGE=$((RETENTION_DAYS * 86400))

EXPIRED_BACKUPS=()

for file in "${VALID_BACKUPS[@]}"; do
	if [[ "$file" == "$LATEST_BACKUP" ]]; then
		continue
	fi

	modified=$(stat -c '%Y' -- "$file")

	if (( CURRENT_TIME - modified >= MIN_AGE )); then
		EXPIRED_BACKUPS+=("$file")
		echo "Expired backup: ${file##*/}"
	fi
done

echo "Expired backups: ${#EXPIRED_BACKUPS[@]}"

if [[ "$MODE" == "--preview" ]]; then
	echo "Preview completed. No files removed."
	exit 0
fi

REMOVED=0

for file in "${EXPIRED_BACKUPS[@]}"; do
	if [[ "$file" == "$LATEST_BACKUP" ]] || ! is_valid_backup "$file"; then
		echo "Skipping changed backup: ${file##*/}"
		continue
	fi

	modified=$(stat -c '%Y' -- "$file")

	if (( CURRENT_TIME - modified < MIN_AGE )); then
		continue
	fi

	rm -- "$file" "${file}.sha256"

	echo "Removed backup ${file##*/}"

	REMOVED=$((REMOVED + 1))
done

echo "Removed backups: $REMOVED"
