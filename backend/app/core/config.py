"""Configuration for EPIC // S.A.G.E backend.

Environment-driven. No secret is hardcoded anywhere in this codebase
(blocker R1 — hardcoded audit signing key, Critical).

- AUDIT_SIGNING_KEY: HMAC key for the S.A.G.E. decision chain and the
  EPIC.OS audit chain (domain-separated). Required in production; in any
  other environment a random ephemeral key is generated per process and a
  warning is logged — chains from that process are not verifiable after
  restart, which is the honest behaviour for a key that was never persisted.
- API_TOKEN: operator bearer token for write endpoints (blocker R2).
  Required in production. In test, "test-token" unless overridden. In
  development an ephemeral token is generated and printed once at startup.
- DATABASE_URL: SQLAlchemy URL. Default matches CI:
  sqlite:///./test.db (local file, Australian residency — data stays here).
- ENVIRONMENT: development | test | ci | production.
"""

import os
import secrets


def _env(name: str, default: str | None = None) -> str | None:
    value = os.environ.get(name)
    if value is None or value == "":
        return default
    return value


class Settings:
    """Application settings, resolved once at import from the environment."""

    def __init__(self) -> None:
        self.environment: str = _env("ENVIRONMENT", "development") or "development"
        self.database_url: str = (
            _env("DATABASE_URL", "sqlite:///./test.db") or "sqlite:///./test.db"
        )
        # Doctrine §5: Australian residency. ap-southeast-2 is the AWS Sydney
        # *commercial* region, not GovCloud (§25 item 4) — recorded as such.
        self.data_residency: str = "Australia (ap-southeast-2, Sydney commercial region)"
        self.api_base_url: str = (
            _env("API_BASE_URL", "http://127.0.0.1:8000") or "http://127.0.0.1:8000"
        )
        self.jwt_secret_key: str | None = _env("JWT_SECRET_KEY")
        # Founder fingerprint (ADR-001 sovereign anchor), if supplied.
        self.founder_fingerprint: str | None = _env("FOUNDER_FINGERPRINT")

        self.ephemeral_signing_key = False
        self.audit_signing_key: str | None = _env("AUDIT_SIGNING_KEY")
        if not self.audit_signing_key:
            if self.environment == "production":
                raise RuntimeError(
                    "AUDIT_SIGNING_KEY is required in production "
                    "(blocker R1: key management must be externalised)"
                )
            self.audit_signing_key = secrets.token_hex(32)
            self.ephemeral_signing_key = True

        self.ephemeral_api_token = False
        self.api_token: str | None = _env("API_TOKEN")
        if not self.api_token:
            if self.environment == "test":
                self.api_token = "test-token"
            elif self.environment == "production":
                raise RuntimeError(
                    "API_TOKEN is required in production "
                    "(blocker R2: endpoints must not be open)"
                )
            else:
                self.api_token = secrets.token_urlsafe(24)
                self.ephemeral_api_token = True

        origins = _env(
            "CORS_ORIGINS",
            "http://localhost:3000,http://127.0.0.1:3000,"
            "http://localhost:5173,http://127.0.0.1:5173",
        )
        self.cors_origins: list[str] = [
            o.strip() for o in (origins or "").split(",") if o.strip()
        ]

        # Waterfall shares — PROVISIONAL MODELLING DEFAULTS ONLY.
        # Doctrine §20 quarantines the "80/15/5" waterfall as unverified; it
        # appears nowhere in this codebase. These shares are configurable
        # parameters for the pricing tool, not doctrine, not a quote, and not
        # a price for any BBMEDS product. Operator share is the remainder.
        self.waterfall_platform_share: float = float(
            _env("WATERFALL_PLATFORM_SHARE", "0.12") or "0.12"
        )
        self.waterfall_royalty_share: float = float(
            _env("WATERFALL_ROYALTY_SHARE", "0.10") or "0.10"
        )


cfg = Settings()
