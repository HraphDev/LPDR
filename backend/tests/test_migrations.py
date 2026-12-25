"""Tests d'application et de retour arrière des migrations Alembic."""

from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect

from backend.app.core.config import get_settings


def test_initial_migration_upgrades_and_downgrades(
    tmp_path: Path, monkeypatch
) -> None:
    """La migration initiale crée puis retire les tables applicatives."""

    database_path = tmp_path / "migrations.db"
    database_url = f"sqlite:///{database_path.as_posix()}"
    monkeypatch.setenv("DATABASE_URL", database_url)
    get_settings.cache_clear()
    config = Config(str(Path(__file__).resolve().parents[2] / "alembic.ini"))

    command.upgrade(config, "head")
    command.check(config)
    engine = create_engine(database_url)
    assert set(inspect(engine).get_table_names()) >= {
        "users",
        "media_files",
        "detections",
        "processing_jobs",
        "model_versions",
    }
    engine.dispose()

    command.downgrade(config, "base")
    engine = create_engine(database_url)
    assert not set(inspect(engine).get_table_names()) & {
        "users",
        "media_files",
        "detections",
        "processing_jobs",
        "model_versions",
    }
    engine.dispose()
    get_settings.cache_clear()
