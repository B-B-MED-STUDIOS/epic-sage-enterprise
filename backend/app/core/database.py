"""Database setup — SQLAlchemy 2.0, SQLite by default.

CI's DATABASE_URL default is sqlite:///./test.db (local file). The same
engine factory accepts any SQLAlchemy URL, so a future Postgres move is a
configuration change, not a code change. SQLite needs
check_same_thread=False for the FastAPI test client.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import cfg

Base = declarative_base()


def _engine_kwargs(database_url: str) -> dict:
    if database_url.startswith("sqlite"):
        return {"connect_args": {"check_same_thread": False}}
    return {}


engine = create_engine(cfg.database_url, **_engine_kwargs(cfg.database_url))
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def init_db() -> None:
    """Create all tables. Safe to call repeatedly (create_all is idempotent)."""
    # Import models so they register on Base before create_all runs.
    import app.models.records  # noqa: F401

    Base.metadata.create_all(bind=engine)


def get_db():
    """FastAPI dependency: one session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
