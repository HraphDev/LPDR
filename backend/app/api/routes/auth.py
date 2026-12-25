"""Endpoints de connexion et de profil utilisateur."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.api.dependencies import get_current_user, get_db, require_admin
from backend.app.core.config import get_settings
from backend.app.models import User
from backend.app.schemas.auth import TokenResponse, UserCreate, UserProfile

router = APIRouter(prefix="/auth", tags=["authentification"])


@router.post("/token", response_model=TokenResponse)
def create_token(
    request: Request,
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    session: Annotated[Session, Depends(get_db)],
) -> TokenResponse:
    """Vérifie les identifiants et retourne un jeton Bearer."""

    service = request.app.state.auth_service
    try:
        token = service.authenticate(session, form_data.username, form_data.password)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="JWT_SECRET_KEY doit être configurée avec au moins 32 octets.",
        ) from exc
    if token is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Nom d'utilisateur ou mot de passe incorrect.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    settings = get_settings()
    return TokenResponse(
        access_token=token,
        expires_in=settings.access_token_expire_minutes * 60,
    )


@router.get("/me", response_model=UserProfile)
def read_current_user(user: Annotated[User, Depends(get_current_user)]) -> User:
    """Retourne le profil du compte associé au jeton."""

    return user


@router.post("/users", response_model=UserProfile, status_code=status.HTTP_201_CREATED)
def create_user(
    user_data: UserCreate,
    request: Request,
    _admin: Annotated[User, Depends(require_admin)],
    session: Annotated[Session, Depends(get_db)],
) -> User:
    """Crée un compte à la demande d'un administrateur."""

    try:
        return request.app.state.auth_service.create_user(
            session=session,
            username=user_data.username,
            email=user_data.email,
            password=user_data.password,
            role=user_data.role,
            minimum_password_length=request.app.state.backend_config.auth.password_min_length,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(exc),
        ) from exc
    except IntegrityError as exc:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ce nom d'utilisateur ou cette adresse e-mail existe déjà.",
        ) from exc
