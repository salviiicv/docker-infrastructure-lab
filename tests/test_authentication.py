import unittest

from urllib.parse import urlencode
from urllib.request import Request
from urllib.error import HTTPError
from http_helpers import (
	BASE_URL,
	create_client,
	login_request,
	authenticated_client,
	get_csrf_token
)


class TestAuthentication(unittest.TestCase):

	def test_unauthenticated_access(self):
		client = create_client()

		for path in ("/", "/devices/new"):
			with self.subTest(path=path):
				with client.open(BASE_URL + path, timeout=5) as response:
					self.assertTrue(
						response.geturl().endswith("/login")
					)

	def test_invalid_credentials(self):
		client = create_client()

		request = login_request(
			client,
			"invalid_test_user",
			"invalid_test_password"
		)

		with self.assertRaises(HTTPError) as error:
			client.open(request, timeout=10)

		self.assertEqual(error.exception.code, 401)
		self.assertIn(
			b"Invalid username or password.",
			error.exception.read()
		)

	def test_authenticated_access(self):
		client = authenticated_client()

		with client.open(BASE_URL, timeout=5) as response:
			self.assertEqual(response.status, 200)
			self.assertIn(
				b"IT Equipment Inventory",
				response.read()
			)

	def test_secure_session_cookie(self):
		client = create_client()

		with client.open(BASE_URL + "/login", timeout=5) as response:
			cookie = response.headers["Set-Cookie"]

		self.assertIn("inventory_session=", cookie)
		self.assertIn("Secure", cookie)
		self.assertIn("HttpOnly", cookie)
		self.assertIn("SameSite=Lax", cookie)

	def test_login_csrf_required(self):
		client = create_client()

		request = Request(
			BASE_URL + "/login",
			data=b"",
			headers={"Referer": BASE_URL + "/login"},
			method="POST"
		)

		with self.assertRaises(HTTPError) as error:
			client.open(request, timeout=5)

		self.assertEqual(error.exception.code, 400)

	def test_logout(self):
		client = authenticated_client()
		token = get_csrf_token(client, "/")

		request = Request(
			BASE_URL + "/logout",
			data=urlencode({"csrf_token": token}).encode(),
			headers={"Referer": BASE_URL + "/"},
			method="POST"
		)

		with client.open(request, timeout=5) as response:
			self.assertTrue(response.geturl().endswith("/login"))

		with client.open(BASE_URL, timeout=5) as response:
			self.assertTrue(response.geturl().endswith("/login"))
