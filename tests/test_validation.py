import unittest

from app.validation import validate_device

class TestValidation(unittest.TestCase):

	def setUp(self):
		self.device = {
			"hostname": "srv-test",
			"ip_address": "192.0.2.50",
			"device_type": "server",
			"operating_system": "Debian 13",
			"location": "Test Lab",
			"status": "active"
		}

	def test_valid_ipv4(self):
		result = validate_device(self.device)
		self.assertEqual(result["ip_address"], "192.0.2.50")

	def test_valid_ipv6(self):
		self.device["ip_address"] = "2001:0db8::1"
		result = validate_device(self.device)
		self.assertEqual(result["ip_address"], "2001:db8::1")

	def test_hostname_normalization(self):
		self.device["hostname"] = " SRV-TEST "
		result = validate_device(self.device)
		self.assertEqual(result["hostname"], "srv-test")

	def test_invalid_hostname(self):
		self.device["hostname"] = "invalid hostname"
		with self.assertRaises(ValueError):
			validate_device(self.device)

	def test_invalid_ip(self):
		self.device["ip_address"] = "999.999.999.999"
		with self.assertRaises(ValueError):
			validate_device(self.device)

	def test_invalid_device_type(self):
		self.device["device_type"] = "unknown"
		with self.assertRaises(ValueError):
			validate_device(self.device)

	def test_invalid_status(self):
		self.device["status"] = "unknown"
		with self.assertRaises(ValueError):
			validate_device(self.device)

	def test_invalid_text(self):
		self.device["location"] = "a" * 101
		with self.assertRaises(ValueError):
			validate_device(self.device)

if __name__ == "__main__":
	unittest.main()
