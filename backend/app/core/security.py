"""Signing and token helpers.

All HMAC work is domain-separated: the domain string is prepended to the
payload before signing so a S.A.G.E. decision hash can never validate as an
EPIC.OS audit hash (and vice versa). Keys come from configuration only —
never a literal in code (blocker R1).
"""

import hashlib
import hmac
import secrets

from app.core.config import cfg


def signing_key_bytes() -> bytes:
    """Return the configured audit signing key as bytes."""
    return cfg.audit_signing_key.encode("utf-8")


def hmac_hex(domain: str, payload: bytes) -> str:
    """Domain-separated HMAC-SHA256, hex-encoded."""
    key = signing_key_bytes()
    message = domain.encode("utf-8") + b"\x00" + payload
    return hmac.new(key, message, hashlib.sha256).hexdigest()


def tokens_match(presented: str | None, expected: str | None) -> bool:
    """Constant-time bearer-token comparison. None never matches."""
    if not presented or not expected:
        return False
    return secrets.compare_digest(presented, expected)


def bearer_token_from_header(authorization: str | None) -> str | None:
    """Extract the token from an `Authorization: Bearer <token>` header."""
    if not authorization:
        return None
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        return None
    return token
