"""Composition de l'application FastAPI et de ses composants au démarrage."""

from __future__ import annotations

import logging
from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI
from sqlalchemy.orm import Session, sessionmaker

from backend.app.api.routes.auth import router as auth_router
from backend.app.api.routes.detection import router as detection_router
from backend.app.api.routes.health import router as health_router
from backend.app.api.routes.history import analytics_router, history_router
from backend.app.core.config import get_settings, load_backend_config
from backend.app.database.session import SessionFactory
from backend.app.pipeline_factory import build_pipeline
from backend.app.services.auth_service import AuthService
from backend.app.storage_factory import build_file_manager
from backend.app.tasks.video import process_video_job
from src.storage.file_manager import FileManager

LOGGER = logging.getLogger(__name__)
PipelineFactory = Callable[[], Any]


def create_app(
    pipeline: Any | None = None,
    session_factory: sessionmaker[Session] | None = None,
    file_manager: FileManager | None = None,
    video_task: Any | None = None,
    pipeline_factory: PipelineFactory | None = None,
) -> FastAPI:
    """Crée l'API avec des dépendances remplaçables dans les tests."""

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        if app.state.pipeline is None and pipeline_factory is not None:
            try:
                app.state.pipeline = pipeline_factory()
            except FileNotFoundError as exc:
                LOGGER.warning("Pipeline indisponible au démarrage : %s", exc)
        yield

    app = FastAPI(
        title="M-ALPR API",
        version="0.1.0",
        description="API de localisation et de reconnaissance de plaques marocaines.",
        lifespan=lifespan,
    )
    app.state.pipeline = pipeline
    app.state.session_factory = session_factory or SessionFactory
    app.state.file_manager = file_manager
    app.state.video_task = video_task
    app.state.auth_service = AuthService(settings=get_settings())
    app.state.backend_config = load_backend_config()
    app.include_router(auth_router, prefix="/api/v1")
    app.include_router(detection_router, prefix="/api/v1")
    app.include_router(health_router, prefix="/api/v1")
    app.include_router(history_router, prefix="/api/v1")
    app.include_router(analytics_router, prefix="/api/v1")
    return app


def _configured_file_manager() -> FileManager | None:
    """Renvoie le client MinIO seulement si ses clés sont présentes."""

    try:
        return build_file_manager(get_settings())
    except ValueError:
        return None

app = create_app(
    pipeline_factory=build_pipeline,
    file_manager=_configured_file_manager(),
    video_task=process_video_job,
)
