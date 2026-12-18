# Docker Infrastructure Lab

![Version](https://img.shields.io/badge/version-0.2.0-blue)
![Language](https://img.shields.io/badge/language-Python-green)
![Platform](https://img.shields.io/badge/platform-Linux-orange)
![Tests](https://img.shields.io/badge/tests-12-blue)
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

## Features

### Application

- Python Flash web application.
- Gunicorn WSGI server.
- Application health endpoint.

### Container Management

- Custom Docker image.
- Lightweight Python base image.
- Docker Compose deployment.
- Automatic restart policy.
- Container health checks.
- Environment-based configuration.
- CPU, memory and process limits.

### Networking

- Custom Docker bridge network.
- Restricted port exposure.
- Remote access through SSH tunneling.

### Security

- Non-root container user.
- Linux capability removal.
- Privilege escalation restrictions.
- Read-only root filesystem.
- Temporary in-memory storage.

### Logging

- HTTP access logging.
- Container log management.
- Automatic log rotation.

### Testing

- Automated integration tests.
- Application availability verification.
- Service health verification.

## Requirements

- Linux operating system.
- Git
- Docker Engine.
- Docker Compose v2.
- Python 3 for automated testing.
- Curl for service verification.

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

Validate the configuration:

```bash
sudo docker compose config --quiet
```

Build and deploy the infrastructure:

```bash
sudo docker compose up -d --build
```

Verify the deployment:

```bash
sudo docker compose ps
```

## Usage

### Application Endpoints

| Endpoint | Description |
|----------|-------------|
| / | Application homepage |
| /health | Service health status |

```bash
curl http://127.0.0.1:8000
curl http://127.0.0.1:8000/health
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
sudo docker compose up -d --build
```

View container logs:

```bash
sudo docker compose logs --tail=50 app
```

Monitor resource usage:

```bash
sudo docker stats --no-stream
```

## Configuration

Local configuration is managed through the `.env` file.

| Parameter | Default | Description |
|-----------|---------|-------------|
| IMAGE_TAG | 0.2.0 | Application image tag |
| HOST_PORT | 8000 | Published application port |

The `.env.example` file provides the default configuration.

The local `.env` file is excluded from version control.
Do not publish sensitive configuration values.

## Automated Testing

The project includes 12 automated tests.

| Test Category | Tests |
|---------------|------:|
| Application integration | 2 |
| Infrastructure validation | 10 |
| Total | 12 |

Run the test suite with the container running
and reporting a healthy status:

```bash
python3 -m unittest discover -s tests -v
```

The application test URL can be configured through
the TEST_BASE_URL environment variable.

## Project Structure

```text
docker-infrastructure-lab/
├── app/
│   ├── main.py
│   └── requirements.txt
├── tests/
│   ├── test_infrastructure.py
│   └── test_service.py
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

- Non-root container execution.
- Restricted port exposure.
- Linux capability removal.
- Privilege escalation restrictions.
- Read-only root filesystem.
- Container resource limits.

The current version does not include authentication,
database persistance or encrypted HTTP connections.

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
- [x] Automated tests.
- [ ] PostgreSQL integration.
- [ ] Persistent data storage.
- [ ] Nginx reverse proxy.
- [ ] Network segmentation.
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
