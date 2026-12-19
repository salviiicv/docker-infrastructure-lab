import unittest
import subprocess

from docker_helpers import inspect_service

class TestProxy(unittest.TestCase):

	@classmethod
	def setUpClass(cls):
		cls.nginx = inspect_service("nginx")
		cls.app = inspect_service("app")
		cls.host = cls.nginx["HostConfig"]

	def test_proxy_health(self):
		self.assertEqual(
			self.nginx["State"]["Health"]["Status"],
			"healthy"
		)

	def test_proxy_network(self):
		networks = self.nginx["NetworkSettings"]["Networks"]
		self.assertEqual(
			set(networks),
			{"docker-infrastructure-lab_frontend"}
		)

	def test_app_network(self):
		networks = self.app["NetworkSettings"]["Networks"]
		self.assertEqual(set(networks), {
			"docker-infrastructure-lab_frontend",
			"docker-infrastructure-lab_backend"
		})

	def test_app_port_not_published(self):
		self.assertFalse(
			self.app["HostConfig"]["PortBindings"]
		)

	def test_proxy_port_binding(self):
		bindings = self.host["PortBindings"]["8443/tcp"]
		self.assertEqual(len(bindings), 1)
		self.assertEqual(bindings[0]["HostIp"], "127.0.0.1")

	def test_proxy_hardening(self):
		self.assertFalse(self.host["Privileged"])
		self.assertTrue(self.host["ReadonlyRootfs"])
		self.assertIn("ALL", self.host["CapDrop"])

	def test_proxy_resources(self):
		self.assertEqual(self.host["NanoCpus"], 500000000)
		self.assertEqual(self.host["Memory"], 128 * 1024 * 1024)
		self.assertEqual(self.host["PidsLimit"], 50)

	def test_proxy_logging(self):
		logs = self.host["LogConfig"]
		self.assertEqual(logs["Type"], "json-file")
		self.assertEqual(logs["Config"]["max-size"], "10m")
		self.assertEqual(logs["Config"]["max-file"], "3")

	def test_proxy_non_root(self):
		uid = subprocess.check_output(
			["sudo", "docker", "compose", "exec", "-T",
				"nginx", "id", "-u"],
			text=True
		).strip()

		self.assertNotEqual(uid, "0")

	def test_proxy_no_new_privileges(self):
		output = subprocess.check_output(
			["sudo", "docker", "compose", "exec", "-T",
				"nginx", "grep", "^NoNewPrivs:", "/proc/1/status"],
			text=True
		)
		self.assertEqual(output.split()[-1], "1")

	def test_backend_internal(self):
		output = subprocess.check_output(
			["sudo", "docker", "network", "inspect",
				"--format", "{{.Internal}}",
				"docker-infrastructure-lab_backend"],
			text=True
		).strip()

		self.assertEqual(output, "true")

if __name__ == "__main__":
	unittest.main()
