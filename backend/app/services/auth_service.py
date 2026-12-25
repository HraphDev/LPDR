"""Logique métier de vérification des identifiants et jetons."""

from sqlalchemy.orm import Session

from backend.app.core.config import Settings, get_settings
from backend.app.core.security import (
    create_access_token,
    hash_password,
    verify_password,
)
from backend.app.models import User
from backend.app.repositories.user_repository import UserRepository


class AuthService:
    """Authentifie un compte et émet son jeton d'accès."""

    def __init__(
        self,
        user_repository: UserRepository | None = None,
        settings: Settings | None = None,
    ) -> None:
        self._users = user_repository or UserRepository()
        self._settings = settings or get_settings()

    def authenticate(self, session: Session, login: str, password: str) -> str | None:
        """Retourne un jeton si les identifiants correspondent à un compte actif."""

        user = self._users.get_by_login(session, login)
        if user is None or not user.is_active:
            return None
        if not verify_password(password, user.password_hash):
            return None
        return self._issue_token(user)

    def create_user(
        self,
        session: Session,
        username: str,
        email: str,
        password: str,
        role: str,
        minimum_password_length: int,
    ) -> User:
        """Crée un compte avec un mot de passe haché et un rôle autorisé."""

        if len(password) < minimum_password_length:
            raise ValueError(
                f"Le mot de passe doit contenir au moins {minimum_password_length} caractères."
            )
        if role not in {"admin", "user"}:
            raise ValueError("Le rôle doit être admin ou user.")
        user = self._users.create(
            session,
            username=username,
            email=str(email),
            password_hash=hash_password(password),
            role=role,
        )
        session.commit()
        session.refresh(user)
        return user

    def _issue_token(self, user: User) -> str:
        """Signe un jeton lié à l'identifiant du compte."""

        return create_access_token(
            subject=str(user.id),
            role=user.role,
            secret_key=self._settings.jwt_secret_key.get_secret_value(),
            expires_minutes=self._settings.access_token_expire_minutes,
        )
