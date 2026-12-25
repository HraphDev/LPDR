"""Requêtes persistantes pour les comptes utilisateurs."""

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from backend.app.models import User


class UserRepository:
    """Encapsule les lectures et écritures de comptes."""

    @staticmethod
    def get_by_login(session: Session, login: str) -> User | None:
        """Cherche un compte par nom d'utilisateur ou adresse e-mail."""

        normalized = login.strip()
        statement = select(User).where(
            or_(User.username == normalized, User.email == normalized.lower())
        )
        return session.scalar(statement)

    @staticmethod
    def get_by_id(session: Session, user_id: int) -> User | None:
        """Charge un compte par sa clé primaire."""

        return session.get(User, user_id)

    @staticmethod
    def create(
        session: Session,
        username: str,
        email: str,
        password_hash: str,
        role: str = "user",
    ) -> User:
        """Crée un compte; la contrainte SQL limite les rôles autorisés."""

        user = User(
            username=username,
            email=email.lower(),
            password_hash=password_hash,
            role=role,
        )
        session.add(user)
        session.flush()
        return user
