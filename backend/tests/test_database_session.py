"""Tests de la fabrique de sessions SQLAlchemy."""

from sqlalchemy import text

from backend.app.database.session import create_database_engine, create_session_factory


def test_memory_sqlite_session_can_execute_queries() -> None:
    """La fabrique de sessions permet les tests sans PostgreSQL."""

    engine = create_database_engine("sqlite://")
    session_factory = create_session_factory(engine)

    with session_factory() as session:
        assert session.scalar(text("SELECT 1")) == 1

    engine.dispose()
