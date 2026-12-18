import json
import subprocess
import unittest

def inspect_service(service):
	container_id = subprocess.check_output(
		["sudo", "docker", "compose", "ps", "-q", service],
		text=True
	).strip()

	output = subprocess.check_output(
		["sudo", "docker", "inspect", container_id],
		text=True
	)

	return json.loads(output)[0]

def query_as_app(sql):
	code = (
		"import json, sys\n"
		"from database import get_connection\n"
		"with get_connection() as conn:\n"
		"	print(json.dumps(conn.execute(sys.argv[1]).fetchone()))"
	)

	output = subprocess.check_output(
		["sudo", "docker", "compose", "exec", "-T",
			"app", "python", "-c", code, sql],
		text=True
	)

	return json.loads(output)

class TestDatabase(unittest.TestCase):

	@classmethod
	def setUpClass(cls):
		cls.db = inspect_service("db")
		cls.app = inspect_service("app")

	def test_database_health(self):
		self.assertEqual(
			self.db["State"]["Health"]["Status"],
			"healthy"
		)

	def test_database_network_isolation(self):
		networks = self.db["NetworkSettings"]["Networks"]
		self.assertEqual(
			set(networks),
			{"docker-infrastructure-lab_backend"}
		)

	def test_database_port_not_published(self):
		self.assertFalse(self.db["HostConfig"]["PortBindings"])

	def test_persistent_volume(self):
		self.assertTrue(any(
			mount["Type"] == "volume"
			and mount["Destination"] == "/var/lib/postgresql/data"
			for mount in self.db["Mounts"]
		))

	def test_app_secrets(self):
		targets = {
			mount["Destination"]
			for mount in self.app["Mounts"]
			if mount["Destination"].startswith("/run/secrets/")
		}

		self.assertEqual(targets, {
			"/run/secrets/postgres_app_password",
			"/run/secrets/flask_secret_key"
		})

	def test_application_database_user(self):
		result = query_as_app(
			"SELECT current_user AS username"
		)
		self.assertEqual(result["username"], "inventory_app")

	def test_application_role_restrictions(self):
		result = query_as_app(
			"SELECT rolsuper, rolcreatedb, rolcreaterole, "
			"rolreplication FROM pg_roles "
			"WHERE rolname = current_user"
		)
		self.assertFalse(any(result.values()))

	def test_application_schema_restrictions(self):
		result = query_as_app(
			"SELECT has_schema_privilege("
			"current_user, 'public', 'CREATE') AS allowed"
		)
		self.assertFalse(result["allowed"])

	def test_application_table_permissions(self):
		for privilege in ("SELECT", "INSERT", "UPDATE", "DELETE"):
			with self.subTest(privilege=privilege):
				result = query_as_app(
					"SELECT has_table_privilege("
					"current_user, 'public.devices', "
					f"'{privilege}') AS allowed"
				)
				self.assertTrue(result["allowed"])

if __name__ == "__main__":
	unittest.main()
