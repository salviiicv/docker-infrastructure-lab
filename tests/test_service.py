import os
import json
import unittest
from urllib.request import urlopen, Request
from urllib.error import HTTPError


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
			self.assertEqual(data["database"], "connected")

	def test_add_form(self):
		with urlopen(BASE_URL + "/devices/new", timeout=5) as response:
			self.assertEqual(response.status, 200)
			self.assertIn(b'name="csrf_token"', response.read())

	def test_csrf_required(self):
		request = Request(
			BASE_URL + "/devices/new",
			data=b"",
			method="POST"
		)

		with self.assertRaises(HTTPError) as error:
			urlopen(request, timeout=5)

		self.assertEqual(error.exception.code, 400)
		self.assertIn(b"CSRF", error.exception.read())

	def test_delete_requires_post(self):
		with self.assertRaises(HTTPError) as error:
			urlopen(BASE_URL + "/devices/2147483647/delete", timeout=5)

		self.assertEqual(error.exception.code, 405)

if __name__ == "__main__":
	unittest.main()
