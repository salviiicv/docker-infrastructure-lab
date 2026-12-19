# Technical Documentation

## 1. Project Overview

Docker Infrastructure Lab is a practical containerized
infrastructure project developed to demonstrate
system administration, networking, security,
automation and service monitoring skills.

The infrastructure provides a web-based IT equipment
inventory supported by PostgreSQL, Nginx and
a dedicated monitoring stack.

## 2. Architecture

The project uses Docker Compose to manage six services.

| Service | Responsibility |
|---------|----------------|
| app | Flask inventory application |
| db | PostgreSQL database |
| nginx | Reverse proxy and TLS termination |
| blackbox | HTTP and HTTPS service probing |
| prometheus | Metrics collection and storage |
| grafana | Monitoring visualization |

The application and monitoring components communicate
through three separated Docker networks.

| Network | Connected services |
|---------|--------------------|
| frontend | nginx, app, blackbox |
| backend | app, db |
| monitoring | blackbox, prometheus, grafana |

The backend network is configured as internal.

Only Nginx and Grafana publish host ports, both
restricted to the loopback interface.

## 3. Execution Flow

The deployment process consists of the following stages:

1. Load environment-based configuration.
2. Generate local credentials and TLS certificates.
3. Build the application image.
4. Initialize persistent volumes and Docker networks.
5. Start services according to dependency conditions.
6. Validate service health.
7. Collect and visualize monitoring metrics.

External inventory requests enter through Nginx
using HTTPS.

Nginx terminates TLS and forwards requests to Gunicorn
through the frontend network.

Flask validates authentication, CSRF tokens and
user input before executing inventory operations.

PostgreSQL queries are performed through the
internal backend network.

## 4. Configuration Management

Docker Compose defines services, networks, volumes,
resource limits and service dependencies.

Non-sensitive configuration is provided through
the .env file, using .env.example as a template.

Sensitive values are generated locally and supplied
through Docker Compose Secrets.

The infrastructure uses separate configuration files
for Nginx, Prometheus, Blackbox Exporter and Grafana.

Certificate identities are defined in
nginx/tls/server.ext.

Local environment files, secret files, certificates
and backups are excluded from version control.

## 5. Resource Management and Persistence

Container resource limits reduce the impact of
individual services on the laboratory host.

| Service | CPU Limit | Memory Limit |
|---------|----------:|-------------:|
| app | 1 | 256MiB |
| db | 1 | 512 MiB |
| nginx | 0.5 | 128MiB |
| blackbox | 0.25 | 128MiB |
| prometheus | 0.5 | 512MiB |
| grafana | 0.5 | 512 MiB |

These values are resource ceilings, not reservations.

The infrastructure uses health checks, restart policies
and process limits to manage container availability.

Container logs are managed using the Docker json-file
logging driver with rotation.

Persistent storage is separated by service.

| Volume | Purpose |
|--------|---------|
| postgres_data | Inventory database |
| prometheus_data | Monitoring metrics |
| grafana_data | Grafana application data |

Database initialization scripts run only when
the PostgreSQL data directory is empty.

Named volumes preserve data across normal
container recreation.

Persistent volumes do not replace independent
backup and recovery procedures.

## 6. Security Design

### Container Isolation

The application, reverse proxy and monitoring services
use restricted container configurations.

Security controls include:

- Non-root execution where supported.
- Linux capability removal.
- Privilege escalation restrictions.
- Read-only root filesystems.
- Explicit writable volumes and temporary filesystems.
- CPU, memory and process limits.

The database is isolated from the frontend and
monitoring networks through the internal backend network.

### Transport Security

Nginx terminates HTTPS using TLS 1.2 and TLS 1.3.

Certificates are signed by a private laboratory CA.

The CA private key is encrypted and never mounted
inside a container.

The Nginx server key is restricted to its owner
and the container group.

For certificate generation and renewal procedures,
see [TLS Setup Guide](tls-setup.md).

### Credential Management

PostgreSQL uses separate administrator and application
roles.

The application role has restricted database
permissions required for inventory operations.

Local service credentials are supplied through
Docker Compose Secrets.

The protected secrets directory use permissions
of 700.

### Application Authentication

The inventory uses a single configured operator.

Password are hashed using scrypt with parameters
N=32768, r=8 and p=3.

Flask uses signed session cookies wiht Secure,
HttpOnly and SameSite=Lax attributes.

Session validity is configured to 30 minutes.

Authentication is required before accessing
inventory management operations.

Additional safeguards include CSRF protection,
parameterized SQL queries, server-side input validation
and cache-control restrictions.

### Reverse Proxy Protection

Nginx applies HTTP security headers, request size
restrictions and request rate limiting.

A separate rate limit is applied to login submissions.

The rate limiter identifies clients using their
observed IP addresses.

## 7. Infrastructure Monitoring

Blackbox Exporter performs HTTP and HTTPS probes
against selected infrastructure endpoints.

| Service | Monitored Endpoint |
|---------|--------------------|
| nginx | http://nginx:8080/nginx-health |
| application_database | http://app:8000/health |
| end_to_end | https://nginx:8443/health |

The end-to-end probe verifies HTTPS using the
laboratory CA certificate.

Prometheus collects probe metrics every 15 seconds.

The main collected metrics include:

- probe_success
- probe_http_status_code
- probe_duration_seconds
- probe_http_ssl
- probe_ssl_earliest_cert_expiry

Metrics retention is configured for seven days
and a storage target of 1 GB.

Grafana uses Prometheus as its default data source.

Dashboards and data sources are provisioned from
version-controlled configuration files.

Historical availability is calculated using a
rolling five-minute average of successful probes.

Service failure and recovery were manually
validated by stopping PostgreSQL and Nginx
independently.

## 8. Backup and Recovery

PostgreSQL backups are generated using pg_dump
in custom archive format.

Temporary backup files are validated before
publication as completed archives.

Each completed backup has a SHA-256 checksum
for integrity verification.

Backup and checksum files use permissions of 600.

The backup directory uses permissions of 700.

An exclusive flock lock prevents concurrent operations
between backup, verification and retention scripts.

Recovery verification uses a temporary database
within the existing PostgreSQL server.

The archive is restored using pg_restore and the
restored inventory table is queried for validation.

The temporary database is removed when the
verification process exits normally.

Retention is based on file modification time and
defaults to 30 days.

The retention process verifies backup filenames,
ownership, permissions and checksums.

The most recent checksum-valid backup is protected.

Cleanup requires an explicit --cleanup argument.

## 9. Automated Testing

The project includes 85 automated tests implemented
using the Python unittest framework.

The test suite combines unit tests and integration
tests against the deployed Docker infrastructure.

Validation covers:

- Application endpoints and inventory forms.
- Container configuration and resource limits.
- Database roles and permissions.
- Network isolation and published ports.
- HTTP security controls.
- Monitoring metrics and dashboard provisioning.
- Backup integrity and restoration.
- Retention policies and concurrent operation protection.
- TLS certificate trust and protocol negotiation.
- Authentication, CSRF and session cookies.

Backup integration tests create independent archives
and remove their test files after execution.

Retention tests use isolated temporary directories
with simulated backup files.

Application integration tests use an authenticated
HTTPS client with certificate verification.

## 10. Continuous Integration

GitHub Actions provides automated validation on
pushes and pull requests targeting the main branch.

Manual workflow execution is also supported.

The CI environment runs on Ubuntu 24.04.

The workflow consists of:

1. Repository checkout.
2. Dependency installation.
3. Bash systax and ShellCheck validation.
4. Python syntax validation.
5. Grafana dashboard JSON validation.
6. Temporary credential and certificate generation.
7. Docker Compose configuration validation.
8. Prometheus and Nginx configuration validation.
9. Infrastructure deployment and health checks.
10. Monitoring readiness verification.
11. Automated test execution.
12. Environment cleanup.

CI credentials and certificates are generated
independently for each execution.

The workflow does not use private laboratory
credentials or existing infrastructure data.

## 11. Exit Codes

The maintenance scripts use standard exit status
conventions.

| Exit Status | Meaning |
|-------------|---------|
| 0 | Successful operation |
| 1 | Validation or application-defined failure |
| Other non-zero values | External command or execution failure |

The CI workflow fails when a required validation,
deployment operation or automated test fails.

## 12. Known Limitations

The infrastructure is intended for educational
and laboratory use rather than production deployment.

- The inventory supports a single configured operator.
- MFA and multi-user management are not implemented.
- Client-side sessions do not provide individual token revocation.
- TLS uses a private laboratory certificate authority.
- Internal application traffic remains HTTP.
- Certificate renewal is manual.
- Backups are stored locally.
- Scheduled backups and off-site recovery and not implemented.
- Recovery verification requires an existing PostgreSQL server.
- Monitoring relies primarily on HTTP and HTTPS probes.
- Missing metrics are not considered service failures.
- Automated alert notifications are not implemented.
- CI validates the infrastructure but does not deplay to production.

## 13. Development Environment

The project was developed using the following
laboratory environment:

| Component | Configuration |
|-----------|---------------|
| Host operating system | Windows |
| Virtualization | Oracle VirtualBox |
| Guest operating system | Debian 13 |
| Virtual CPUs | 2 |
| Memory | 4 GB |
| Virtual disk | 40 GB |
| Container engine | Docker |
| Orchestration | Docker Compose |
| Continuous inteegration | GitHub Actions |
| CI operating system | Ubuntu 24.04 |

Remote access is established through SSH tunnels
between the Windows host and the Debian virtual machine.

## 14. Demonstration Screenshots

### Inventory Authentication

![Inventory Login](screenshots/login.png)

### IT Equipment Inventory

![Inventory Dashboard](screenshots/inventory.png)

### Infrastructure Monitoring

![Grafana Dashboard](screenshots/grafana-dashboard.png)

### Continuous Integration

![GitHub Actions](screenshots/github-actions.png)
