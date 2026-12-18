import os
from pathlib import Path

import psycopg
from psycopg.rows import dict_row

def get_connection():
	password = Path(
		os.environ["DB_PASSWORD_FILE"]
	).read_text(encoding="utf-8").strip()

	return psycopg.connect(
		host=os.environ["DB_HOST"],
		port=int(os.environ["DB_PORT"]),
		dbname=os.environ["DB_NAME"],
		user=os.environ["DB_USER"],
		password=password,
		connect_timeout=3,
		row_factory=dict_row
	)

def get_devices():
	with get_connection() as conn:
		return conn.execute(
			"""
			SELECT id, hostname,
				host(ip_address) AS ip_address,
				device_type, operating_system,
				location, status
			FROM public.devices
			ORDER BY id
			"""
		).fetchall()

def create_device(device):
	with get_connection() as conn:
		result = conn.execute(
			"""
			INSERT INTO public.devices
				(hostname, ip_address, device_type,
					operating_system, location, status)
			VALUES (%s, %s, %s, %s, %s, %s)
			RETURNING id
			""",
			(
				device["hostname"],
				device["ip_address"],
				device["device_type"],
				device["operating_system"],
				device["location"],
				device["status"]
			)
		)

		return result.fetchone()["id"]

def get_device(device_id):
	with get_connection() as conn:
		return conn.execute(
			"""
			SELECT id, hostname,
				host(ip_address) AS ip_address,
				device_type, operating_system,
				location, status
			FROM public.devices
			WHERE id = %s
			""",
			(device_id,)
		).fetchone()

def update_device(device_id, device):
	with get_connection() as conn:
		result = conn.execute(
			"""
			UPDATE public.devices
			SET hostname = %s,
				ip_address = %s,
				device_type = %s,
				operating_system = %s,
				location = %s,
				status = %s
			WHERE ID = %s
			""",
			(
				device["hostname"],
				device["ip_address"],
				device["device_type"],
				device["operating_system"],
				device["location"],
				device["status"],
				device_id
			)
		)

		return result.rowcount > 0

def delete_device(device_id):
	with get_connection() as conn:
		result = conn.execute(
			"DELETE FROM public.devices WHERE id = %s",
			(device_id,)
		)

		return result.rowcount > 0
