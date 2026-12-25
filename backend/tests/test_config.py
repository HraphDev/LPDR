"""Tests de lecture et validation de la configuration backend."""

from pathlib import Path

import pytest
import yaml

from backend.app.core.config import get_settings, load_backend_config


def test_settings_read_environment_without_exposing_secrets(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Les paramètres sont lus depuis l'environnement avec valeurs sensibles masquées."""

    monkeypatch.setenv("DATABASE_URL", "sqlite:///test.db")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-only-secret")
    get_settings.cache_clear()

    settings = get_settings()

    assert settings.database_url == "sqlite:///test.db"
    assert settings.jwt_secret_key.get_secret_value() == "test-only-secret"
    assert "test-only-secret" not in str(settings.jwt_secret_key)

    get_settings.cache_clear()


def test_backend_yaml_is_loaded_and_validated(tmp_path: Path) -> None:
    """Les limites de fichiers et la conservation viennent du YAML."""

    path = tmp_path / "backend.yaml"
    path.write_text(
        yaml.safe_dump(
            {
                "uploads": {
                    "max_bytes": 1024,
                    "allowed_content_types": ["image/png"],
                },
                "inference": {
                    "detector_weights": "models/detection/best.pt",
                    "recognizer_weights": "models/recognition/svm.joblib",
                    "plate_formats": "configs/plate_formats.yaml",
                    "character_classes": "configs/character_classes.yaml",
                },
                "auth": {"password_min_length": 12},
                "retention": {"media_days": 14, "cleanup_hour_utc": 4},
                "video": {"max_duration_seconds": 30, "max_frames": 900},
            }
        ),
        encoding="utf-8",
    )

    config = load_backend_config(path)

    assert config.uploads.max_bytes == 1024
    assert config.uploads.allowed_content_types == ["image/png"]
    assert config.retention.media_days == 14
    assert config.retention.cleanup_hour_utc == 4
    assert config.video.max_duration_seconds == 30
    assert config.video.max_frames == 900


def test_backend_yaml_rejects_non_positive_limits(tmp_path: Path) -> None:
    """Les tailles et durées non positives sont rejetées."""

    path = tmp_path / "backend.yaml"
    path.write_text(
        "uploads:\n  max_bytes: 0\n  allowed_content_types: [image/png]\n"
        "retention:\n  media_days: 30\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError):
        load_backend_config(path)
