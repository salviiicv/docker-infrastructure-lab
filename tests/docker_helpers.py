import json
import subprocess

def inspect_service(service):
	container_id = subprocess.check_output(
		["sudo", "docker", "compose", "ps", "-q", service],
		text=True
	).strip()

	if not container_id:
		raise RuntimeError(f"Service is not running: {service}")

	output = subprocess.check_output(
		["sudo", "docker", "inspect", container_id],
		text=True
	)

	return json.loads(output)[0]
