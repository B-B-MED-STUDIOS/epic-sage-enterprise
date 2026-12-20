"""Test configuration.

Environment is set BEFORE any app module is imported (config reads env
at import time): a throwaway signing key, a known operator token, and a
temporary SQLite database. Every test gets a fresh schema, a reset flow
graph and Simulation mode.
"""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

_TMP = tempfile.mkdtemp(prefix="epic-sage-test-")
os.environ["AUDIT_SIGNING_KEY"] = "test-signing-key-that-is-long-enough-for-tests"
os.environ["API_TOKEN"] = "test-operator-token"
os.environ["ENVIRONMENT"] = "test"
os.environ["DATABASE_URL"] = f"sqlite:///{_TMP}/test.db"
os.environ["CORS_ORIGINS"] = "http://localhost:3000"

import pytest  # noqa: E402

from app.core.database import Base, engine  # noqa: E402
from app.services.epicos.runtime import EpicosRuntime  # noqa: E402
from app.services.flow.graph import get_flow_graph  # noqa: E402

TEST_TOKEN = "test-operator-token"
AUTH_HEADERS = {"Authorization": f"Bearer {TEST_TOKEN}"}


@pytest.fixture(autouse=True)
def _fresh_state():
    """Fresh database schema, zeroed flow graph, Simulation mode per test."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    get_flow_graph().reset()
    EpicosRuntime.reset_mode()
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client():
    """FastAPI TestClient with the app imported after env setup."""
    from fastapi.testclient import TestClient

    from app.main import app

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture()
def db_session():
    """A direct database session (for service-level tests)."""
    from app.core.database import SessionLocal

    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
