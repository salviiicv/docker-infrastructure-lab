import json
import subprocess
import unittest

class TestInfrastructure(unittest.TestCase):

	@classmethod
	def setUpClass(cls):
		container_id = subprocess.check_output(
			["sudo", "docker", "compose", "ps", "-q", "app"],
			text=True
		).strip()

		output = subprocess.check_output(
			["sudo", "docker", "inspect", container_id],
			text=True
		)

		container = json.loads(output)[0]
		cls.config = container["Config"]
		cls.host = container["HostConfig"]
		cls.state = container["State"]
		cls.networks = container["NetworkSettings"]["Networks"]

	def test_non_root_user(self):
		self.assertEqual(self.config["User"], "app")

	def test_privileged_mode(self):
		self.assertFalse(self.host["Privileged"])

	def test_readonly_filesystem(self):
		self.assertTrue(self.host["ReadonlyRootfs"])

	def test_capabilities(self):
		self.assertIn("ALL", self.host["CapDrop"])

	def test_restart_policy(self):
		self.assertEqual(
			self.host["RestartPolicy"]["Name"],
			"unless-stopped"
		)

	def test_resource_limits(self):
		self.assertEqual(self.host["NanoCpus"], 1000000000)
		self.assertEqual(self.host["Memory"], 256 * 1024 * 1024)
		self.assertEqual(self.host["PidsLimit"], 100)

	def test_logging_configuration(self):
		logs = self.host["LogConfig"]
		self.assertEqual(logs["Type"], "json-file")
		self.assertEqual(logs["Config"]["max-size"], "10m")
		self.assertEqual(logs["Config"]["max-file"], "3")

	def test_network(self):
		self.assertIn(
			"docker-infrastructure-lab_frontend",
			self.networks
		)

	def test_health_status(self):
		self.assertEqual(
			self.state["Health"]["Status"],
			"healthy"
		)

	def test_no_new_privileges(self):
		output = subprocess.check_output(
			["sudo", "docker", "compose", "exec", "-T",
				"app", "grep", "^NoNewPrivs:", "/proc/1/status"],
			text=True
		)
		self.assertEqual(output.split()[-1], "1")

if __name__ == "__main__":
	unittest.main()
