import unittest
import json
import subprocess
import base64
import time

from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlencode
from docker_helpers import inspect_service


def query_prometheus(expression):
	query = urlencode({"query": expression})
	url = f"http://127.0.0.1:9090/api/v1/query?{query}"

	output = subprocess.check_output(
		["sudo", "docker", "compose", "exec", "-T",
			"prometheus", "wget", "-q", "-O", "-", url],
		text=True,
		timeout=20
	)

	response = json.loads(output)

	if response["status"] != "success":
		raise RuntimeError("Prometheus query failed")

	return response["data"]["result"]


class TestMonitoring(unittest.TestCase):

	@classmethod
	def setUpClass(cls):
		cls.blackbox = inspect_service("blackbox")
		cls.prometheus = inspect_service("prometheus")
		cls.grafana = inspect_service("grafana")

	def test_monitoring_health(self):
		for service in (
			self.blackbox,
			self.prometheus,
			self.grafana
		):
			with self.subTest(service=service["Name"]):
				self.assertEqual(
					service["State"]["Health"]["Status"],
					"healthy"
				)

	def test_monitoring_networks(self):
		prefix = "docker-infrastructure-lab_"

		for service, expected in (
			(self.blackbox, {"frontend", "monitoring"}),
			(self.prometheus, {"monitoring"}),
			(self.grafana, {"monitoring"})
		):

			with self.subTest(service=service["Name"]):
				networks = service["NetworkSettings"]["Networks"]
				self.assertEqual(
					set(networks),
					{prefix + name for name in expected}
				)

	def test_monitoring_port_bindings(self):
		self.assertFalse(
			self.blackbox["HostConfig"]["PortBindings"]
		)

		self.assertFalse(
			self.prometheus["HostConfig"]["PortBindings"]
		)

		bindings = self.grafana["HostConfig"]["PortBindings"]

		self.assertEqual(set(bindings), {"3000/tcp"})
		self.assertEqual(len(bindings["3000/tcp"]), 1)
		self.assertEqual(
			bindings["3000/tcp"][0]["HostIp"],
			"127.0.0.1"
		)

	def test_monitoring_hardening(self):
		for service in (
			self.blackbox,
			self.prometheus,
			self.grafana
		):

			with self.subTest(service=service["Name"]):
				host = service["HostConfig"]
				self.assertFalse(host["Privileged"])
				self.assertIn("ALL", host["CapDrop"])

	def test_monitoring_read_only(self):
		for service in (
			self.blackbox,
			self.prometheus,
			self.grafana
		):

			with self.subTest(service=service["Name"]):
				self.assertTrue(
					service["HostConfig"]["ReadonlyRootfs"]
			)

	def test_monitoring_persistent_volumes(self):
		for service, destination in (
			(self.prometheus, "/prometheus"),
			(self.grafana, "/var/lib/grafana")
		):

			with self.subTest(service=service["Name"]):
				self.assertTrue(any(
					mount["Type"] == "volume"
					and mount["Destination"] == destination
					and mount["RW"]
					for mount in service["Mounts"]
				))

	def test_probe_sucess(self):
		results = query_prometheus("probe_success")

		values = {
			item["metric"]["service"]: float(item["value"][1])
			for item in results
		}

		self.assertEqual(values, {
			"nginx": 1,
			"application_database": 1,
			"end_to_end": 1
		})

	def test_probe_http_status(self):
		results = query_prometheus("probe_http_status_code")

		values = {
			item["metric"]["service"]: float(item["value"][1])
			for item in results
		}

		self.assertEqual(values, {
			"nginx": 200,
			"application_database": 200,
			"end_to_end": 200
		})

	def test_probe_duration(self):
		results = query_prometheus("probe_duration_seconds")

		self.assertEqual(len(results), 3)

		for item in results:
			with self.subTest(service=item["metric"]["service"]):
				self.assertGreaterEqual(
					float(item["value"][1]), 0
				)

	def grafana_request(self, path):
		env = dict(
			entry.split("=", 1)
			for entry in self.grafana["Config"]["Env"]
		)

		user = env["GF_SECURITY_ADMIN_USER"]

		secret = (
			Path(__file__).resolve().parents[1]
			/ "secrets/grafana_admin_password.txt"
		)

		password = secret.read_text().strip()

		token = base64.b64encode(
			f"{user}:{password}".encode()
		).decode()

		port = self.grafana["HostConfig"]["PortBindings"]
		port = port["3000/tcp"][0]["HostPort"]

		request = Request(
			f"http://127.0.0.1:{port}{path}",
			headers={"Authorization": f"Basic {token}"}
		)

		with urlopen(request, timeout=10) as response:
			return json.load(response)

	def test_grafana_datasource(self):
		data = self.grafana_request(
			"/api/datasources/uid/prometheus-lab"
		)

		self.assertEqual(data["type"], "prometheus")
		self.assertEqual(data["url"], "http://prometheus:9090")

	def test_grafana_dashboard(self):
		data = self.grafana_request(
			"/apis/dashboard.grafana.app/v1/namespaces/"
			"default/dashboards/infrastructure-lab"
		)

		dashboard = data["spec"]

		self.assertEqual(
			dashboard["title"],
			"Docker Infrastructure Lab"
		)

		self.assertEqual(len(dashboard["panels"]), 5)

	def test_https_probe(self):
		results = query_prometheus(
			'probe_http_ssl{job="http_probe",service="end_to_end"}'
		)

		self.assertEqual(len(results), 1)
		self.assertEqual(float(results[0]["value"][1]), 1)

	def test_tls_certificate_expiry(self):
		results = query_prometheus(
			'probe_ssl_earliest_cert_expiry{job="http_probe",service="end_to_end"}'
		)

		self.assertEqual(len(results), 1)

		expiry = float(results[0]["value"][1])

		self.assertGreater(expiry, time.time())

	def test_monitoring_resources(self):
		for service, cpu, memory, pids in (
			(self.blackbox, 250000000, 128, 50),
			(self.prometheus, 500000000, 512, 100),
			(self.grafana, 500000000, 512, 150)
		):
			with self.subTest(service=service["Name"]):
				host = service["HostConfig"]

				self.assertEqual(host["NanoCpus"], cpu)
				self.assertEqual(host["Memory"], memory * 1024 * 1024)
				self.assertEqual(host["PidsLimit"], pids)

	def test_monitoring_logging(self):
		for service in (
			self.blackbox,
			self.prometheus,
			self.grafana
		):

			with self.subTest(service=service["Name"]):
				logs = service["HostConfig"]["LogConfig"]

				self.assertEqual(logs["Type"], "json-file")
				self.assertEqual(logs["Config"]["max-size"], "10m")
				self.assertEqual(logs["Config"]["max-file"], "3")
