from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings
from app.db.models import Base

# Created at import time, but it only connects when first used.
engine = create_engine(settings.database_url, pool_size=10, max_overflow=20, pool_pre_ping=True)
SessionLocal = sessionmaker(engine, expire_on_commit=False)


def get_session() -> Iterator[Session]:
    """One session per request: opened here, closed when the request ends."""
    with SessionLocal() as session:
        yield session


def init_db() -> None:
    """Creates the tables that don't exist yet. (A real project would use migrations.)"""
    Base.metadata.create_all(engine)
