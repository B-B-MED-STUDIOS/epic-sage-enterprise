"""API dependencies: database session and operator authentication.

Reads are open. Writes require the operator bearer token (blocker R2,
prototype stage): a single operator token from the EPIC_SAGE_API_TOKEN
environment variable, compared in constant time. Full per-user JWT auth
is a recorded follow-up, not built here.
"""

from __future__ import annotations

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.config import cfg
from app.core.database import SessionLocal
from app.core.security import tokens_match

_bearer = HTTPBearer(auto_error=False)


def get_db():
    """Yield a database session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def require_operator_token(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> str:
    """Require a valid operator bearer token for write endpoints."""
    token = credentials.credentials if credentials is not None else ""
    if not tokens_match(token, cfg.api_token):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Operator token required.",
        )
    return token


def get_db_session() -> Session:
    """Direct session for scripts (seed.py)."""
    return SessionLocal()
