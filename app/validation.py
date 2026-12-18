import ipaddress
import re

DEVICE_TYPES = (
	"server", "workstation", "router", "switch",
	"firewall", "access point", "other"
)

STATUSES = ("active", "inactive", "maintenance")

def validate_device(form):
	fields = (
		"hostname", "ip_address", "device_type",
		"operating_system", "location", "status"
	)

	data = {
		field: form.get(field, "").strip()
		for field in fields
	}

	data["hostname"] = data["hostname"].lower()

	if not re.fullmatch(
		r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?",
		data["hostname"]
	):
		raise ValueError("Invalid hostname.")

	if "%" in data["ip_address"]:
		raise ValueError("Invalid IP address.")

	try:
		data["ip_address"] = str(
			ipaddress.ip_address(data["ip_address"])
		)
	except ValueError:
		raise ValueError("Invalid IP address.") from None

	if data["device_type"] not in DEVICE_TYPES:
		raise ValueError("Invalid device type.")

	if data["status"] not in STATUSES:
		raise ValueError("Invalid device status.")

	for field in ("operating_system", "location"):
		if not 1 <= len(data[field]) <= 100:
			raise ValueError("Invalid operating system or location.")

		if not data[field].isprintable():
			raise ValueError("Invalid characters.")

	return data
