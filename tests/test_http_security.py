import os
import unittest

from urllib.error import HTTPError
from urllib.request import Request, urlopen

BASE_URL = os.getenv("TEST_BASE_URL", "http://127.0.0.1:8000")


class TestHTTPSecurity(unittest.TestCase):

	def test_proxy_health_endpoint(self):
		with urlopen(BASE_URL + "/nginx-health", timeout=5) as response:
			self.assertEqual(response.status, 200)
			self.assertEqual(response.read().strip(), b"healthy")

	def test_security_headers(self):
		with urlopen(BASE_URL, timeout=5) as response:
			headers = response.headers

			self.assertEqual(headers["X-Content-Type-Options"], "nosniff")
			self.assertEqual(headers["X-Frame-Options"], "DENY")
			self.assertEqual(headers["Referrer-Policy"], "same-origin")
			self.assertIn("camera=()", headers["Permissions-Policy"])

	def test_content_security_policy(self):
		with urlopen(BASE_URL, timeout=5) as response:
			policy = response.headers["Content-Security-Policy"]

			self.assertIn("script-src 'none'", policy)
			self.assertIn("object-src 'none'", policy)
			self.assertIn("frame-ancestors 'none'", policy)
			self.assertIn("form-action 'self'", policy)

	def test_server_tokens(self):
		with urlopen(BASE_URL, timeout=5) as response:
			self.assertEqual(response.headers["Server"], "nginx")

	def test_request_body_limit(self):
		request = Request(
			BASE_URL + "/devices/new",
			data=b"x" * 65536,
			method="POST"
		)

		with self.assertRaises(HTTPError) as error:
			urlopen(request, timeout=5)

		self.assertEqual(error.exception.code, 413)
		self.assertEqual(
			error.exception.headers["X-Frame-Options"], "DENY"
		)

if __name__ == "__main__":
	unittest.main()
