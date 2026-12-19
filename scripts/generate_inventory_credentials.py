#!/usr/bin/env python3

import os
import stat

from getpass import getpass
from pathlib import Path
from werkzeug.security import generate_password_hash


os.umask(0o077)

PROJECT_DIR = Path(__file__).resolve().parents[1]
SECRET_DIR = PROJECT_DIR / "secrets"
SECRET_FILE = SECRET_DIR / "inventory_password_hash.txt"

SECRET_DIR.mkdir(mode=0o700, exist_ok=True)

if (
	SECRET_DIR.is_symlink()
	or SECRET_DIR.stat().st_uid != os.getuid()
	or stat.S_IMODE(SECRET_DIR.stat().st_mode) != 0o700
):
	raise SystemExit("Error: Insecure secrets directory.")

if SECRET_FILE.exists() or SECRET_FILE.is_symlink():
	raise SystemExit("Error: Credentials already exist.")

password = getpass("Inventory password: ")
confirmation = getpass("Confirm password: ")

if password != confirmation:
	raise SystemExit("Error: Passwords do not match.")

if not 15 <= len(password) <= 128:
	raise SystemExit("Error: Password must contain 15 to 128 characters.")

password_hash = generate_password_hash(
	password,
	method="scrypt:32768:8:3"
)

with SECRET_FILE.open("x", encoding="utf-8") as file:
	file.write(password_hash + "\n")

SECRET_FILE.chmod(0o644)

print("Inventory credentials generated successfully.")
