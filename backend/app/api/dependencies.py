"""Dépendances FastAPI pour la base et les comptes authentifiés."""

from collections.abc import Generator
from typing import Annotated, Any

import jwt
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from backend.app.core.config import get_settings
from backend.app.core.security import decode_access_token
from backend.app.models import User
from backend.app.repositories.user_repository import UserRepository
from src.storage.file_manager import FileManager

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token")


def get_db(request: Request) -> Generator[Session, None, None]:
    """Fournit une session créée par la fabrique attachée à l'application."""

    session = request.app.state.session_factory()
    try:
        yield session
    finally:
        session.close()


def get_pipeline(request: Request) -> Any:
    """Injecte le pipeline chargé une seule fois au démarrage."""

    pipeline = request.app.state.pipeline
    if pipeline is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Le pipeline n'est pas prêt : vérifiez les poids et règles de reconnaissance.",
        )
    return pipeline


def get_file_manager(request: Request) -> FileManager:
    """Injecte le client MinIO configuré pour cette instance API."""

    file_manager = request.app.state.file_manager
    if file_manager is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Le stockage MinIO n'est pas configuré.",
        )
    return file_manager


def get_video_task(request: Request) -> Any:
    """Injecte la tâche Celery de traitement vidéo."""

    video_task = request.app.state.video_task
    if video_task is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="La file Celery n'est pas configurée.",
        )
    return video_task


def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    session: Annotated[Session, Depends(get_db)],
) -> User:
    """Valide le jeton puis recharge le rôle courant depuis la base."""

    settings = get_settings()
    try:
        claims = decode_access_token(token, settings.jwt_secret_key.get_secret_value())
        user_id = int(str(claims["sub"]))
    except (jwt.InvalidTokenError, KeyError, TypeError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Jeton invalide ou expiré.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    user = UserRepository.get_by_id(session, user_id)
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Compte inactif ou inconnu.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def require_admin(user: Annotated[User, Depends(get_current_user)]) -> User:
    """Refuse l'accès aux routes réservées aux administrateurs."""

    if user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Rôle administrateur requis.",
        )
    return user
