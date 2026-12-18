import os
import json
import unittest
from urllib.request import urlopen


BASE_URL = os.getenv("TEST_BASE_URL", "http://127.0.0.1:8000")

class TestService(unittest.TestCase):

	def test_index(self):
		with urlopen(BASE_URL, timeout=5) as response:
			self.assertEqual(response.status, 200)
			self.assertTrue(response.read())

	def test_health(self):
		with urlopen(BASE_URL + "/health", timeout=5) as response:
			self.assertEqual(response.status, 200)
			data = json.load(response)
			self.assertEqual(data["status"], "healthy")


if __name__ == "__main__":
	unittest.main()
