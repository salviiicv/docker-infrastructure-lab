import hashlib
import stat
import subprocess
import unittest

from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]

class TestBackup(unittest.TestCase):

	@classmethod
	def setUpClass(cls):
		result = subprocess.run(
			["./scripts/backup_database.sh"],
			cwd=PROJECT_DIR,
			capture_output=True,
			text=True,
			timeout=60,
			check=True
		)

		location = result.stdout.split("Location: ")[-1].strip()

		cls.backup = Path(location)
		cls.checksum = Path(f"{cls.backup}.sha256")

		if cls.backup.parent != PROJECT_DIR / "backups":
			raise RuntimeError("Unexpected backup location")

		cls.addClassCleanup(cls.backup.unlink, missing_ok=True)
		cls.addClassCleanup(cls.checksum.unlink, missing_ok=True)

	def test_backup_creation(self):
		self.assertTrue(self.backup.is_file())
		self.assertGreater(self.backup.stat().st_size, 0)
		self.assertTrue(self.checksum.is_file())

	def test_backup_permissions(self):
		for file in (self.backup, self.checksum):
			with self.subTest(file=file.name):
				self.assertEqual(
					stat.S_IMODE(file.stat().st_mode),
					0o600
				)

	def test_backup_checksum(self):
		with self.backup.open("rb") as file:
			digest = hashlib.file_digest(file, "sha256").hexdigest()

		self.assertEqual(
			self.checksum.read_text().split(),
			[digest, self.backup.name]
		)

	def test_backup_restoration(self):
		result = subprocess.run(
			["./scripts/verify_backup.sh", self.backup.name],
			cwd=PROJECT_DIR,
			capture_output=True,
			text=True,
			timeout=90,
			check=True
		)

		self.assertIn(
			"Backup restoration completed successfully.",
			result.stdout
		)

	def test_invalid_backup_filename(self):
		result = subprocess.run(
			["./scripts/verify_backup.sh", "../invalid.dump"],
			cwd=PROJECT_DIR,
			capture_output=True,
			text=True,
			timeout=10
		)

		self.assertNotEqual(result.returncode, 0)
		self.assertIn(
			"Invalid backup filename",
			result.stderr
		)
