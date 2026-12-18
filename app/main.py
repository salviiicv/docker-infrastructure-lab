from flask import Flask, jsonify, render_template, request, redirect, url_for, abort
import psycopg
from database import get_connection, get_devices, create_device, get_device, update_device, delete_device
from validation import validate_device, DEVICE_TYPES, STATUSES

import os
from pathlib import Path
from flask_wtf.csrf import CSRFProtect

app = Flask(__name__)

app.config["SECRET_KEY"] = Path(
	os.environ["FLASK_SECRET_KEY_FILE"]
).read_text(encoding="utf-8").strip()

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

csrf = CSRFProtect(app)

@app.route("/")
def index():
	try:
		devices = get_devices()
		return render_template("index.html", devices=devices)
	except (psycopg.Error, OSError, KeyError, ValueError):
		app.logger.warning("Inventory query failed")
		return "Inventory temporarily unavailable", 503

def render_device_form(title, device, error=None, status_code=200):
	return render_template(
		"device_form.html",
		title=title,
		device=device,
		device_types=DEVICE_TYPES,
		statuses=STATUSES,
		error=error,
	), status_code

@app.route("/devices/new", methods=["GET", "POST"])
def add_device():
	if request.method == "GET":
		return render_device_form("Add Device", {})

	try:
		device = validate_device(request.form)
	except ValueError as error:
		return render_device_form(
			"Add Device", request.form, str(error), 400
		)

	try:
		create_device(device)
	except psycopg.errors.UniqueViolation:
		return render_device_form(
			"Add Device", device, "Hostname already exists.", 409
		)
	except (psycopg.Error, OSError, KeyError, ValueError):
		app.logger.warning("Device creation failed")
		return render_device_form(
			"Add Device", device, "Inventory temporarily unavailable.", 503
		)

	return redirect(url_for("index"), code=303)

@app.route("/devices/<int:device_id>/edit", methods=["GET", "POST"])
def edit_device(device_id):
	if request.method == "GET":
		try:
			device = get_device(device_id)
		except (psycopg.Error, OSError, KeyError, ValueError):
			return "Inventory temporarily unavailable", 503

		if device is None:
			abort(404)

		return render_device_form("Edit Device", device)

	try:
		device = validate_device(request.form)
	except ValueError as error:
		return render_device_form(
			"Edit Device", request.form, str(error), 400
		)

	try:
		updated = update_device(device_id, device)
	except psycopg.errors.UniqueViolation:
		return render_device_form(
			"Edit Device", device, "Hostname already exists.", 409
		)
	except (psycopg.Error, OSError, KeyError, ValueError):
		app.logger.warning("Device update failed")
		return render_device_form(
			"Edit Device", device, "Inventory temporarily unavailable.", 503
		)

	if not updated:
		abort(404)


	return redirect(url_for("index"), code=303)

@app.route("/devices/<int:device_id>/confirm-delete")
def confirm_delete(device_id):
	try:
		device = get_device(device_id)
	except (psycopg.Error, OSError, KeyError, ValueError):
		return "Inventory temporarily unavailable", 503

	if device is None:
		abort(404)

	return render_template("confirm_delete.html", device=device)

@app.route("/devices/<int:device_id>/delete", methods=["POST"])
def remove_device(device_id):
	try:
		deleted = delete_device(device_id)
	except (psycopg.Error, OSError, KeyError, ValueError):
		app.logger.warning("Device deletion failed")
		return "Inventory temporarily unavailable", 503

	if not deleted:
		abort(404)

	return redirect(url_for("index"), code=303)


@app.route("/health")
def health():
	try:
		with get_connection() as conn:
			conn.execute("SELECT 1").fetchone()

		return jsonify({
			"status": "healthy",
			"database": "connected"
		}), 200

	except (psycopg.Error, OSError, KeyError, ValueError):
		app.logger.warning("Database health check failed")

		return jsonify({
			"status": "unhealthy",
			"database": "unavailable"
		}), 503


if __name__ == "__main__":
	app.run(host="0.0.0.0", port=8000)
