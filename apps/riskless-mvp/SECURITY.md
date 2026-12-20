# Security Policy

## Supported Versions

| Version | Supported |
|---|---|
| 0.x (MVP) | ✅ |

## Reporting a Vulnerability

Do **not** open a public GitHub issue for security vulnerabilities.

Email: security@bbmedstudios.com

Please include:
- Description of the vulnerability
- Steps to reproduce
- Potential impact
- Suggested fix (optional)

We aim to respond within 48 hours and resolve critical issues within 7 days.

## Security Controls

- Server-side lock and self-exclusion enforcement (Redis + Postgres)
- JWT authentication with short-lived tokens
- Amounts stored as integer cents; no payment tokens persisted
- Secrets managed via environment variables; production uses Vault or cloud KMS
- Dependabot and Snyk enabled for dependency scanning
- Scheduled third-party pentest planned before public launch
