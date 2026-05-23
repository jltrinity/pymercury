from collections.abc import Generator
from pathlib import Path
import logging

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.shared.config import settings
from app.shared.logging import get_logger

logger = get_logger(__name__)


class Base(DeclarativeBase):
    pass


Path("data").mkdir(exist_ok=True)
settings.upload_dir.mkdir(parents=True, exist_ok=True)

logger.debug("Creating SQLAlchemy engine with URL: %s", settings.database_url)
engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False},
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def init_db() -> None:
    from app.infrastructure.db import models  # noqa: F401
    logger.info("Creating database tables if they do not exist")
    Base.metadata.create_all(bind=engine)
    logger.debug("Database tables created/verified")


def get_session() -> Generator[Session, None, None]:
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()

