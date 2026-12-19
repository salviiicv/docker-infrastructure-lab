# TLS Setup Guide

This guide describes the creation of a private certificate
authority and HTTPS server certificate for the laboratory.

## Certificate Authority

These commands are intended for a new installation.
Do not overwrite an existing certificate authority.

Create the protected certificate directory:

```bash
mkdir -m 700 certs
```

Generate an encrypted CA private key:

```bash
(umask 077; openssl genpkey -algorithm RSA \
	-aes-265-cbc \
	-pkeyopt rsa_keygen_bits:3072 \
	-out certs/ca.key(
```

Generate the root certificate:

```bash
openssl req -new -x509 \
	-key certs/ca.key \
	-sha256 \
	-days 365 \
	-out certs/ca.crt \
	-subj "/CN=Docker Infrastructure Lab Root CA" \
	-addext "basicConstraints=critical,CA:TRUE,pathlen:0" \
	-addext "keyUsage=critical,keyCertSign,cRLSign"
```

## Server Certificate

Generate the server private key:

```bash
(umask 077; openssl genpkey -algorithm RSA \
	-pkeyopt rsa_keygen_bits:2048 \
	-out certs/server.key)
```

Create a certificate signing request:

```bash
openssl req -new \
	-key certs/server.key \
	-out certs/server.csr \
	-subj "/CN=localhost"
```

Sign the server certificate

```bash
openssl x509 -req \
	-in certs/server.csr \
	-CA certs/ca.crt \
	-CAkey certs/ca.key \
	-CAcreateserial \
	-out certs/server.crt \
	-days 90 \
	-sha256 \
	-extfile nginx/tls/server.ext \
	-extensions server_cert
```

## File Permissions

Set restricted permissions for the private keys:

```bash
chmod 600 certs/ca.key
sudo chgrp 101 certs/server.key
chmod 640 certs/server.key
chmod 644 certs/ca.crt certs/server.crt
```

GID 101 corresponds to the Nginx container used
in the laboratory. Verify this identity if the
container image is changed.

The encrypted CA private key must never be mounted
inside any container.

## Certificate Verification

Verify the server certificate:

```bash
openssl verify -CAfile certs/ca.crt \
	-purpose sslserver \
	-verify_hostname localhost \
	certs/server.crt
```

Inspect the certificate identities and validity:

```bash
openssl x509 -in certs/server.crt \
	-noout -dates -ext subjectAltName
```

Alter deploying Docker Compose, verify HTTPS:

```bash
curl --cacert certs/ca.crt \
	https://127.0.0.1:8000/health
```

## Client Trust

Only import the public CA certificate on trusted
laboratory clients.

Convert it to DER format:

```bash
openssl x509 -in certs/ca.crt \
	-outform DER -out certs/ca.cer

sha256sum certs/ca.cer
```

After transferring the public certificate to Windows,
verify its SHA-256 checksum:

```powershell
Get-FileHash .\ca.cer -Algorithm SHA256
```

If the checksum matches, the certificate may be imported
into the current user's trusted root certificate store:

```powershell
Import-Certificate -FilePath .\ca.cer -CertStoreLocation Cert:\CurrentUser\Root
```

This grants trust to the certificate authority for the
current user, not exclusively for this application.

Remove the laboratory CA from trusted certificate stores
when it is no longer required.

Do not bypass browser certificate warnings or disable
TLS certificate verification.

## Server Certificate Renewal

The root CA certificate is valid for 365 days.
The server certificate is valid for 90 days.

Before renewing the server certificate, verify than
the CA remains valid for at least 90 days:

```bash
openssl x509 -in certs/ca.crt \
	-checkend 7776000 -noout
```

If the existing server key remains trusted, sign
a new certificate using the existing CSR:

```bash
openssl x509 -req \
	-in certs/server.csr \
	-CA certs/ca.crt \
	-CAkey certs/ca.key \
	-CAcreateserial \
	-out certs/server.crt.new \
	-days 90 \
	-sha256 \
	-extfile nginx/tls/server.ext \
	-extensions server_cert
```

Verify the new certificate before replacing the
existing certificate:

```bash
openssl verify -CAfile certs/ca.crt \
	-purpose sslserver \
	-verify_hostname localhost \
	certs/server.crt.new
```

Only after successful verification:

```bash
chmod 644 certs/server.crt.new
mv -- certs/server.crt.new certs/server.crt

sudo docker compose up -d --force-recreate --no-deps --wait nginx
```

Verify HTTPS connectivity and the certificate expiration
metric in Grafana after renewal.

If a private key is compromised, generate a new key.
If the CA expires or is compromised, replace it and
update the trust configuration on laboratory clients.

## Security Considerations

This certificate authority is intended for a private
laboratory and is not publicly trusted.

Private key files must remain excluded for Git
and Docker build contexts.

Certificate renewal is currently a manual procedure.
