"""Création et injection des sessions SQLAlchemy."""

from collections.abc import Generator

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app.core.config import get_settings


def create_database_engine(database_url: str | None = None) -> Engine:
    """Construit un moteur compatible PostgreSQL et SQLite de test."""

    url = database_url or get_settings().database_url
    options: dict[str, object] = {"pool_pre_ping": True}
    if url.startswith("sqlite:"):
        options["connect_args"] = {"check_same_thread": False}
        if url in {"sqlite://", "sqlite:///:memory:"}:
            options["poolclass"] = StaticPool
    return create_engine(url, **options)


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    """Construit une fabrique de sessions liée à un moteur donné."""

    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


engine = create_database_engine()
SessionFactory = create_session_factory(engine)


def get_db() -> Generator[Session, None, None]:
    """Fournit une session à une requête puis la ferme."""

    session = SessionFactory()
    try:
        yield session
    finally:
        session.close()
