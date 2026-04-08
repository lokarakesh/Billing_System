"""
Database engine, session factory, and base declarative class.
Uses SQLAlchemy 2.x async-compatible setup.
Supports both PostgreSQL (production) and SQLite (dev/test).
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

from app.core.config import get_settings

settings = get_settings()

# Normalise async SQLite URL → sync for simplicity with FastAPI BackgroundTasks
# For PostgreSQL use: postgresql+psycopg2://...
_db_url = settings.database_url.replace("sqlite+aiosqlite", "sqlite")

engine = create_engine(
    _db_url,
    connect_args={"check_same_thread": False} if "sqlite" in _db_url else {},
    pool_pre_ping=True,
    echo=settings.app_env == "development",
)

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
)


class Base(DeclarativeBase):
    pass


def get_db():
    """FastAPI dependency — yields a DB session and closes it after the request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()