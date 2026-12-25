"""Commandes locales de création de compte sans argument de mot de passe."""

import argparse
from getpass import getpass

from sqlalchemy.exc import IntegrityError

from backend.app.core.config import get_settings, load_backend_config
from backend.app.database.session import SessionFactory
from backend.app.schemas.auth import UserCreate
from backend.app.services.auth_service import AuthService


def main() -> None:
    """Crée un utilisateur ou le premier administrateur local."""

    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    create_user = subparsers.add_parser("create-user")
    create_user.add_argument("--username", required=True)
    create_user.add_argument("--email", required=True)
    create_user.add_argument("--role", choices=("admin", "user"), default="user")
    args = parser.parse_args()

    password = getpass("Mot de passe : ")
    confirmation = getpass("Confirmer le mot de passe : ")
    if password != confirmation:
        parser.error("Les mots de passe ne correspondent pas.")
    try:
        user_data = UserCreate(
            username=args.username,
            email=args.email,
            password=password,
            role=args.role,
        )
    except ValueError as exc:
        parser.error(str(exc))

    settings = get_settings()
    config = load_backend_config()
    service = AuthService(settings=settings)
    try:
        with SessionFactory() as session:
            user = service.create_user(
                session,
                username=user_data.username,
                email=str(user_data.email),
                password=user_data.password,
                role=user_data.role,
                minimum_password_length=config.auth.password_min_length,
            )
    except (IntegrityError, ValueError) as exc:
        parser.error(str(exc))
    print(f"Compte créé : {user.username} ({user.role})")


if __name__ == "__main__":
    main()
