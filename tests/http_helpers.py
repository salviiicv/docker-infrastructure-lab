import os
import ssl
import re

from pathlib import Path
from http.cookiejar import CookieJar
from urllib.parse import urlencode
from urllib.request import Request, build_opener, HTTPCookieProcessor, HTTPSHandler, urlopen as _urlopen


BASE_URL = os.getenv(
	"TEST_BASE_URL",
	"https://127.0.0.1:8000"
)

CA_FILE = Path(__file__).resolve().parents[1] / "certs/ca.crt"

if not BASE_URL.startswith("https://"):
	raise RuntimeError("HTTPS is required for application tests")

TLS_CONTEXT = ssl.create_default_context(
	cafile=str(CA_FILE)
)

def urlopen(url, timeout=5):
	return _urlopen(
		url,
		timeout=timeout,
		context=TLS_CONTEXT
	)

def create_client():
	return build_opener(
		HTTPSHandler(context=TLS_CONTEXT),
		HTTPCookieProcessor(CookieJar())
	)

def get_csrf_token(client, path="/login"):
	with client.open(BASE_URL + path, timeout=5) as response:
		html = response.read().decode("utf-8")

	match = re.search(
		r'name="csrf_token" value="([^"]+)"',
		html
	)

	if not match:
		raise RuntimeError("CSRF token not found")

	return match.group(1)

def login_request(client, username, password):
	token = get_csrf_token(client)

	data = urlencode({
		"username": username,
		"password": password,
		"csrf_token": token
	}).encode()

	return Request(
		BASE_URL + "/login",
		data=data,
		headers={"Referer": BASE_URL + "/login"},
		method="POST"
	)

def authenticated_client():
	username = os.getenv(
		"TEST_INVENTORY_USERNAME", "inventory_operator"
	)

	password = os.getenv("TEST_INVENTORY_PASSWORD")

	if not password:
		raise RuntimeError("TEST_INVENTORY_PASSWORD is required")

	client = create_client()
	request = login_request(client, username, password)

	with client.open(request, timeout=10) as response:
		if b"IT Equipment Inventory" not in response.read():
			raise RuntimeError("Authentication failed")

	return client
