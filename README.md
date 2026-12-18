# Docker Infrastructure Lab

![Version](https://img.shields.io/badge/version-0.1.0-blue)
![Language](https://img.shields.io/badge/language-Python-green)
![Platform](https://img.shields.io/badge/platform-Linux-orange)
![Tests](https://img.shields.io/badge/tests-2-blue)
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
- Automatic restart policy.
- Container health checks.

### Security

- Non-root container user.
- Restrict port exposure.
- Remote access through SSH tunneling.

### Testing

- Automated integration tests.
- Application availability verification.

## Requirements

- Linux operating system.
- Docker Engine.
- Docker CLI.
- Python 3 for automated testing.
- Curl for service verification.

The project was developed on Debian 13

## Installation

Build the Docker image:

```bash
sudo docker build -t docker-infrastructure-lab:0.1.0 .
```

Create and start the container:

```bash
sudo docker run -d --name inventory-app \
	--restart unless-stopped \
	-p 127.0.0.1:8000:8000 \
	docker-infrastructure-lab:0.1.0
```

Verify the deployment:

```bash
sudo docker ps
```

## Usage

### Application Endpoints

| Endpoint | Description |
|----------|-------------|
| / | Application homepage |
| /health | Service health status |

Verify application availability:

```bash
curl http://127.0.0.1:8000
```

Verify service health:

```bash
curl http://127.0.0.1:8000/health
```

### Container Management

View container logs:

```bash
sudo docker logs inventory-app
```

Stop the application:

```bash
sudo docker stop inventory-app
```

Start the application:

```bash
sudo docker start inventory-app
```

## Automated Testing

The project includes 2 automated integration tests.

| Test Category | Tests |
|---------------|------:|
| Application availability | 1 |
| Health endpoint validation | 1 |
| Total | 2 |

Run the test suite with the container running:

```bash
python3 -m unitttest discover -s tests -v
```

## Project Structure

```text
docker-infrastructure-lab/
├── app/
│   ├── main.py
│   └── requirements.txt
├── tests/
│   └── test_service.py
├── .dockerignore
├── .gitignore
├── Dockerfile
├── LICENSE
└── README.md
```

## Security and Limitations

Docker Infrastructure Lab is designed as a practical
infrastructure project rather than a production-ready
enterprise platform.

The application runs as a non-root user inside the
container and is exposed only through a local port
by default.

The current version does not include authentication,
database persistence or encrypted HTTP connections.

## Roadmap

- [x] Initial web application.
- [x] Custom Docker image.
- [x] Non-root container execution.
- [x] Container health checks.
- [x] Automatic restart policy.
- [x] Automated integration tests.
- [ ] Docker Compose deployment.
- [ ] PostgreSQL integration.
- [ ] Persistent data storage.
- [ ] Nginx reverse proxy.
- [ ] Network segmentation.
- [ ] Monitoring and logging.
- [ ] Infrastructure hardening.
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
