import hashlib
import os
import shutil
import subprocess
import tempfile
import time
import unittest
import fcntl

from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]


class TestBackupRetention(unittest.TestCase):

	def setUp(self):
		temporary = tempfile.TemporaryDirectory()
		self.addCleanup(temporary.cleanup)

		self.root = Path(temporary.name)
		self.backups = self.root / "backups"
		self.scripts = self.root / "scripts"

		self.backups.mkdir(mode=0o700)
		self.scripts.mkdir()

		shutil.copy2(
			PROJECT_DIR / "scripts/backup_retention.sh",
			self.scripts
		)

	def create_backup(self, name, age_days):
		backup = self.backups / name
		checksum = Path(f"{backup}.sha256")

		backup.write_bytes(b"Simulated backup data")

		digest = hashlib.sha256(
			backup.read_bytes()
		).hexdigest()

		checksum.write_text(f"{digest}  {name}\n")

		timestamp = time.time() - age_days * 86400

		for file in (backup, checksum):
			file.chmod(0o600)
			os.utime(file, (timestamp, timestamp))

		return backup

	def run_retention(self, mode, check=True, days="30"):
		return subprocess.run(
			[str(self.scripts / "backup_retention.sh"), mode],
			cwd=self.root,
			env={**os.environ, "BACKUP_RETENTION_DAYS": days},
			capture_output=True,
			text=True,
			timeout=10,
			check=check
		)

	def test_retention_preview(self):
		old = self.create_backup(
			"inventory-20260101T000000Z-AAAAAA.dump", 31
		)
		self.create_backup(
			"inventory-20260102T000000Z-BBBBBB.dump", 0
		)

		result = self.run_retention("--preview")

		self.assertIn("Expired backups: 1", result.stdout)
		self.assertTrue(old.exists())

	def test_retention_cleanup(self):
		old = self.create_backup(
			"inventory-20260101T000000Z-AAAAAA.dump", 31
		)
		recent = self.create_backup(
			"inventory-20260102T000000Z-BBBBBB.dump", 0
		)

		result = self.run_retention("--cleanup")

		self.assertIn("Removed backups: 1", result.stdout)
		self.assertFalse(old.exists())
		self.assertFalse(Path(f"{old}.sha256").exists())
		self.assertTrue(recent.exists())

	def test_latest_backup_protected(self):
		backup = self.create_backup(
			"inventory-20260101T000000Z-AAAAAA.dump", 60
		)

		result = self.run_retention("--cleanup")

		self.assertIn("Removed backups: 0", result.stdout)
		self.assertTrue(backup.exists())

	def test_invalid_backup_preserved(self):
		old = self.create_backup(
			"inventory-20260101T000000Z-AAAAAA.dump", 31
		)
		self.create_backup(
			"inventory-20260102T000000Z-BBBBBB.dump", 0
		)

		Path(f"{old}.sha256").write_text("Invalid checksum")

		result = self.run_retention("--cleanup")

		self.assertIn("Skipping invalid backup", result.stdout)
		self.assertTrue(old.exists())

	def test_invalid_retention_period(self):
		result = self.run_retention(
			"--cleanup", check=False, days="0"
		)

		self.assertNotEqual(result.returncode, 0)
		self.assertIn("Invalid retention period", result.stderr)

	def test_retention_lock(self):
		fd = os.open(self.backups, os.O_RDONLY)
		self.addCleanup(os.close, fd)

		fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)

		result = self.run_retention("--cleanup", check=False)

		self.assertNotEqual(result.returncode, 0)
		self.assertIn(
			"Another backup operation is running",
			result.stderr
		)
