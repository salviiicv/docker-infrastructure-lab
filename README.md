# Docker Infrastructure Lab

![Version](https://img.shields.io/badge/version-0.4.0-blue)
![Language](https://img.shields.io/badge/language-Python-green)
![Platform](https://img.shields.io/badge/platform-Linux-orange)
![Tests](https://img.shields.io/badge/tests-48-blue)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

A containerized infrastructure lab focused on service
deployment, networking, security and automation.

Developed with Docker, Python and Flask.

## Overview

Docker Infrastructure Lab simulates the deployment
and administration of a small enterprise infrastructure
using containerization technologies.

The project focuses on automation, maintainability,
service availability and security-conscious design.

## Architecture

```mermaid
flowchart TD
	Client["Client / SSH tunnel"]

	subgraph	Docker["Docker Compose"]
		Nginx["Nginx - TCP 8080"]
		App["Flask + Gunicorn - TCP 8000"]
		DB["PostgreSQL 17 - TCP 5432"]
		Volume[("postgres_data")]

		Nginx -->|frontend| App
		App --> |backend - internal| DB
		DB --> Volume
	end

	Client -->|127.0.0.1:8000| Nginx
```

Only Nginx publishes a port on the host.

The application communicates with Nginx through
the frontend network and PostgreSQL through
the internal backend network.

## Features

### Application

- Python Flash web application.
- Gunicorn WSGI server.
- Web-based IT equipment inventory.
- Complete CRUD functionality.
- IPv4 and IPv6 validation.
- Database-aware health endpoint.

### Database

- PostgreSQL 17 integration.
- Automated database initialization.
- Persistent Docker volume.
- Relational database schema.
- Simulated inventory data.

### Container Management

- Custom Docker image.
- Lightweight Python base image.
- Docker Compose deployment.
- Automatic restart policy.
- Container health checks.
- Environment-based configuration.
- CPU and memory limits.

### Networking

- Custom Docker bridge network.
- Internal backend network.
- Frontend and backend network segmentation.
- Unpublished application and database ports.
- Restricted reverse proxy port exposure.
- Remote access through SSH tunneling.

### Reverse Proxy

- Unprivileged Nginx container.
- Centralized HTTP traffic management.
- Dynamic Docker DNS resolution.
- Independent proxy health endpoint.
- HTTP security headers.
- Request body size limits.
- Request rate limiting.

### Security

- Non-root application and proxy containers.
- Linux capability removal.
- Privilege escalation restrictions.
- Read-only application and proxy filesystems.
- Restricted database user.
- Docker Compose Secrets.
- Automated secret generation.
- CSRF protection.
- Parameterized SQL queries.

### Logging

- HTTP access logging.
- Application container log management.
- Automatic application log rotation.
- Nginx access and error logging.
- Automatic reverse proxy log rotation.

### Testing

- Automated integration tests.
- Infrastructure configuration validation.
- Database permission verification.
- Input validation unit tests.
- Reverse proxy configuration validation.
- Network segmentation verification.
- HTTP security header validation.

## Screenshots

### IT Equipment Inventory

![Inventory Dashboard](docs/screenshots/inventory.png)

The demonstration inventory uses simulated device data
to avoid exposing private infrastructure information.

## Requirements

- Linux operating system.
- Git.
- Docker Engine.
- Docker Compose v2.
- Python 3 for automated testing.
- Curl for service verification.
- Bash.

The project was developed on Debian 13

## Installation

Clone the repository:

```bash
git clone https://github.com/salviiicv/docker-infrastructure-lab.git
cd docker-infrastructure-lab
```

Create the local configuration for a new installation:

```bash
cp .env.example .env
chmod 600 .env
```

Generate the required secrets:

```bash
./scripts/generate_secrets.sh
```

The scripts generates random credentials without
overwriting existing secret files.

Validate the configuration:

```bash
sudo docker compose config --quiet
```

Build and deploy the infrastructure:

```bash
sudo docker compose up -d --build --wait
```

Verify the deployment:

```bash
sudo docker compose ps
```

## Usage

Access the inventory through:

```text
http://127.0.0.1:8000
```

The application supports device registration, inspection,
modification and deletion through a web interface.

### Application Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Inventory homepage |
| GET | `/health` | Application and database health |
| GET | `/nginx-health` | Reverse proxy health |
| GET, POST | `/devices/new` | Device registration |
| GET, POST | `/devices/<id>/edit` | Device modification |
| GET | `/devices/<id>/confirm-delete` | Deletion confirmation |
| POST | `/devices/<id>/delete` | Delete deletion |

Verify service health:

```bash
curl -i http://127.0.0.1:8000/health
```

The health endpoint returns HTTP 200 when PostgreSQL
is reachable and HTTP 503 with it is unavailable.

Verify reverse proxy availability:

```bash
curl http://127.0.0.1:8000/nginx-health
```

### Container Management

Stop the infrastructure:

```bash
sudo docker compose stop
```

Start the infrastructure:

```bash
sudo docker compose start
```

Rebuild and update the infrastructure:

```bash
sudo docker compose up -d --build --wait
```

View container logs:

```bash
sudo docker compose logs --tail=50 nginx app db
```

Monitor resource usage:

```bash
sudo docker stats --no-stream
```

### Data Persistance

PostgreSQL stores its data in the persistent
Docker volume named `postgres_data` within Compose.

Recreate the infrastructure while preserving data:

```bash
sudo docker compose down
sudo docker compose up -d --wait
```

Do not use the `--volumes` option when removing the
infrastructure unless permanent data deletion is intended.

Databae initilitation scripts are executed only
when the database data directory is empty.

The initial inventory contains simulated device data
for demonstration purposes.

## Configuration

Local configuration is managed through the `.env` file.

| Parameter | Default | Description |
|-----------|---------|-------------|
| IMAGE_TAG | 0.4.0 | Application image tag |
| HOST_PORT | 8000 | Published reverse proxy port |
| POSTGRES_DB | inventory | Database name |
| POSTGRES_USER | inventory_admin | Initial database administrator |

The `.env.example` file provides the default configuration.

PostgreSQL initialization settings are applied when
the database volume is created for the first time.

### Reverse Proxy Configuration

Nginx configuration is stored in:

`nginx/conf.d/default.conf`

| Parameter | Value |
|-----------|-------|
| Internal listening port | 8080 |
| Upstream service | app:8000 |
| DNS resolver | 127.0.0.11 |
| Maximum request body | 32 KiB |
| Request rate limit | 10 requests/second per IP |
| Request burst | 20 |
| Upstream connection timeout | 3 seconds |
| Upstream read timeout | 30 seconds |

Nginx provides centralized HTTP traffic management,
security headers and request filtering.

### Secrets Managements

The projects uses Docker Composer Secrets to provide
credentials to the required services.

Secret files:

- `secrets/postgres_admin_password.txt`
- `secrets/postgres_app_password.txt`
- `secrets/flask_secret_key.txt`

Secrets are stored locally in a protected directory
and excluded from Git and Docker build contexts.

Local secret files are not encrypted at rest.

Do not publish or regenerate existing database
credentials without a proper password rotation process.

## Automated Testing

The project includes 48 automated tests.

| Test Category | Tests |
|---------------|------:|
| Application integration | 5 |
| Infrastructure validation | 10 |
| Database configuration and permissions | 9 |
| Input validation | 8 |
| Reverse proxy and network segmentation | 11 |
| HTTP security | 5 |
| Total | 48 |

Run the test suite with all three services running
and reporting a healthy status:

```bash
python3 -m unittest discover -s tests -v
```

The application test URL can be configured through
the TEST_BASE_URL environment variable.

Tests do not modify existing inventory records.

Run static analysis on the secret generation scripts:

```bash
shellcheck scripts/generate_secrets.sh
```

Additional manual validation includes:

- Database and application failure recovery.
- Persistent data verification.
- HTTP request rate limiting.

## Project Structure

```text
docker-infrastructure-lab/
├── app/
│   ├── static/
│   │   └── style.css
│   ├── templates/
│   │   ├── confirm_delete.html
│   │   ├── device_form.html
│   │   └── index.html
│   ├── database.py
│   ├── main.py
│   ├── requirements.txt
│   └── validation.py
├── database/
│   └── init/
│       ├── 01-schema.sql
│       ├── 02-permissions.sql
│       └── 03-demo-data.sql
├── docs/
│   └── screenshots/
│       └── inventory.png
├── nginx/
│   └── conf.d/
│       └── default.conf
├── scripts/
│   └── generate_secrets.sh
├── tests/
│   ├── docker_helpers.py
│   ├── test_database.py
│   ├── test_http_security.py
│   ├── test_infrastructure.py
│   ├── test_proxy.py
│   ├── test_service.py
│   └── test_validation.py
├── .dockerignore
├── .env.example
├── .gitignore
├── compose.yaml
├── Dockerfile
├── LICENSE
└── README.md
```

## Security and Limitations

Docker Infrastructure Lab is designed as a practical
infrastructure project rather than a production-ready
enterprise platform.

Security measures include:

- Non-root application and proxy container execution.
- Linux capability removal.
- Privilege escalation restrictions.
- Read-only application and proxy filesystem.
- Container resource limits.
- Internal database network.
- Restricted PostgreSQL user permissions.
- Unpublished database port.
- Docker Compose Secrets.
- CSRF protection.
- Parameterized SQL queries.
- Server-side input validation.
- Frontend and backend network segmentation.
- Reverse proxy as the only published service.
- HTTP security headers.
- Content Security Policy.
- HTTP request body size limits.
- Request rate limiting.

The current version does not include user
authentication or HTTPS.

The application should remain accessible only
within a trusted laboratory environment.

CSRF protection does not replace authentication
or authorization.

Persistent storage does not replace database backups.

Request rate limiting is based on the client IP
observed by Nginx.

Multiple clients behind a shared gateway or SSH
tunnel may share the same request limit.

## Roadmap

- [x] Initial web application.
- [x] Custom Docker image.
- [x] Non-root container execution.
- [x] Container health checks.
- [x] Automatic restart policy.
- [x] Docker Compose deployment.
- [x] Environment-based configuration.
- [x] Custom Docker network.
- [x] Container logging and log rotation.
- [x] Resource limits.
- [x] Basic container hardening.
- [x] PostgreSQL integration.
- [x] Persistent data storage.
- [x] Complete inventory CRUD.
- [x] Database permission management.
- [x] Docker Compose Secrets.
- [x] Automated testing.
- [x] Nginx reverse proxy.
- [x] Full network segmentation.
- [x] HTTP security headers.
- [x] Request size and rate limiting.
- [ ] Infrastructure monitoring.
- [ ] Advanced infrastructure hardening.
- [ ] Backup and recovery.
- [ ] Continuous integration.
- [ ] Technical documentation.

## Author

**Salvador Caro**

Developed by [salviiicv](https://github.com/salviiicv).

Systems and Network Administration (ASIR) student.

Interesed in Linux system administration, infrastructure,
automation and DevOps.

Developed as a practical portfolio project to demonstrate
system administration and infrastructure management skills.

## License

This project is distributed under the MIT License.

See the [LICENSE](LICENSE) file for more information.
