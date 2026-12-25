"""Chargement des paramètres de l'API et de ses limites configurables."""

from functools import lru_cache
from pathlib import Path
from typing import Annotated

import yaml
from pydantic import BaseModel, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    """Paramètres fournis par l'environnement ou le fichier `.env`."""

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = "postgresql+psycopg://localhost:5432/m_alpr"
    jwt_secret_key: SecretStr = SecretStr("")
    access_token_expire_minutes: Annotated[int, Field(gt=0)] = 30
    minio_endpoint: str = "localhost:9000"
    minio_access_key: SecretStr = SecretStr("")
    minio_secret_key: SecretStr = SecretStr("")
    minio_bucket: str = "malpr-media"
    minio_secure: bool = False
    redis_url: str = "redis://localhost:6379/0"


class UploadConfig(BaseModel):
    """Types et taille maximale des fichiers reçus."""

    max_bytes: Annotated[int, Field(gt=0)]
    allowed_content_types: list[str] = Field(min_length=1)


class RetentionConfig(BaseModel):
    """Durée de conservation des médias en jours."""

    media_days: Annotated[int, Field(gt=0)]
    cleanup_hour_utc: Annotated[int, Field(ge=0, le=23)]


class InferenceConfig(BaseModel):
    """Chemins des poids et règles nécessaires au moteur d'inférence."""

    detector_weights: str
    recognizer_weights: str
    plate_formats: str
    character_classes: str


class AuthConfig(BaseModel):
    """Politique minimale des comptes créés par l'application."""

    password_min_length: Annotated[int, Field(gt=0)]


class VideoConfig(BaseModel):
    """Limites de durée et de nombre de frames pour chaque upload vidéo."""

    max_duration_seconds: Annotated[float, Field(gt=0)]
    max_frames: Annotated[int, Field(gt=0)]


class BackendConfig(BaseModel):
    """Paramètres applicatifs non secrets lus depuis YAML."""

    uploads: UploadConfig
    inference: InferenceConfig
    auth: AuthConfig
    retention: RetentionConfig
    video: VideoConfig


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Construit les paramètres d'environnement une seule fois par processus."""

    return Settings()


def load_backend_config(path: Path | None = None) -> BackendConfig:
    """Lit et valide le YAML de configuration de l'API."""

    config_path = path or PROJECT_ROOT / "configs" / "backend.yaml"
    with config_path.open(encoding="utf-8") as config_file:
        payload = yaml.safe_load(config_file)
    if not isinstance(payload, dict):
        raise TypeError(f"Configuration YAML invalide : {config_path}")
    return BackendConfig.model_validate(payload)
