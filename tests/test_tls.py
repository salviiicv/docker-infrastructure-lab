import http.client
import subprocess
import socket
import ssl
import unittest

from urllib.parse import urlsplit
from http_helpers import BASE_URL, TLS_CONTEXT


class TestTLS(unittest.TestCase):

	@classmethod
	def setUpClass(cls):
		url = urlsplit(BASE_URL)
		cls.host = url.hostname
		cls.port = url.port or 443

	def test_tls_protocol(self):
		with socket.create_connection(
			(self.host, self.port), timeout=5
		) as connection:
			with TLS_CONTEXT.wrap_socket(
				connection, server_hostname=self.host
			) as tls:
				self.assertIn(
					tls.version(),
					("TLSv1.2", "TLSv1.3")
				)

	def test_certificate_identity(self):
		with socket.create_connection(
			(self.host, self.port), timeout=5
		) as connection:
			with TLS_CONTEXT.wrap_socket(
				connection, server_hostname=self.host
			) as tls:
				certificate = tls.getpeercert()

		names = certificate["subjectAltName"]

		self.assertIn(("DNS", "localhost"), names)
		self.assertIn(("DNS", "nginx"), names)
		self.assertIn(("IP Address", "127.0.0.1"), names)

	def test_untrusted_certificate_rejected(self):
		context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)

		with socket.create_connection(
			(self.host, self.port), timeout=5
		) as connection:
			with self.assertRaises(ssl.SSLCertVerificationError):
				with context.wrap_socket(
					connection, server_hostname=self.host
				):
					pass

	def test_plain_http_rejected(self):
		connection = http.client.HTTPConnection(
			self.host, self.port, timeout=5
		)

		try:
			connection.request("GET", "/health")
			response = connection.getresponse()
			self.assertEqual(response.status, 400)
		finally:
			connection.close()

	def test_internal_http_restricted(self):
		result = subprocess.run(
			["sudo", "docker", "compose", "exec", "-T",
				"nginx", "wget", "-S", "-O", "/dev/null",
				"http://127.0.0.1:8080/health"],
			capture_output=True,
			text=True,
			timeout=10
		)

		self.assertNotEqual(result.returncode, 0)
		self.assertIn("404", result.stderr)
