"""Tests du service d'authentification avec une base SQLite éphémère."""

from sqlalchemy.orm import Session

from backend.app.core.config import get_settings
from backend.app.core.security import hash_password
from backend.app.database.base import Base
from backend.app.database.session import create_database_engine
from backend.app.models import User
from backend.app.services.auth_service import AuthService


def test_auth_service_issues_token_for_valid_active_user(monkeypatch) -> None:
    """Un compte actif reçoit un jeton après vérification du mot de passe."""

    monkeypatch.setenv("JWT_SECRET_KEY", "auth-service-test-key-with-32-bytes-minimum")
    monkeypatch.setenv("ACCESS_TOKEN_EXPIRE_MINUTES", "20")
    get_settings.cache_clear()
    engine = create_database_engine("sqlite://")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        session.add(
            User(
                username="reader",
                email="reader@example.test",
                password_hash=hash_password("test-password"),
                role="user",
            )
        )
        session.commit()

        token = AuthService().authenticate(session, "reader", "test-password")

        assert token is not None

    get_settings.cache_clear()
    engine.dispose()


def test_auth_service_rejects_wrong_password_and_inactive_user(monkeypatch) -> None:
    """Un mauvais mot de passe ou un compte désactivé ne reçoit aucun jeton."""

    monkeypatch.setenv("JWT_SECRET_KEY", "auth-service-test-key-with-32-bytes-minimum")
    get_settings.cache_clear()
    engine = create_database_engine("sqlite://")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        session.add(
            User(
                username="disabled",
                email="disabled@example.test",
                password_hash=hash_password("test-password"),
                role="user",
                is_active=False,
            )
        )
        session.add(
            User(
                username="active",
                email="active@example.test",
                password_hash=hash_password("test-password"),
                role="user",
            )
        )
        session.commit()
        service = AuthService()

        assert service.authenticate(session, "active", "incorrect") is None
        assert service.authenticate(session, "disabled", "test-password") is None
        assert service.authenticate(session, "missing", "test-password") is None

    get_settings.cache_clear()
    engine.dispose()
