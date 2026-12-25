"""Hachage des mots de passe et émission des jetons JWT."""

from datetime import UTC, datetime, timedelta

import jwt
from pwdlib import PasswordHash
from pwdlib.exceptions import UnknownHashError

_password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Produit un hachage Argon2id pour un mot de passe non vide."""

    if not password:
        raise ValueError("Le mot de passe ne peut pas être vide.")
    return _password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """Vérifie un mot de passe sans propager les formats de hachage inconnus."""

    try:
        return _password_hasher.verify(password, password_hash)
    except UnknownHashError:
        return False


def create_access_token(
    subject: str,
    role: str,
    secret_key: str,
    expires_minutes: int,
) -> str:
    """Signe un JWT d'accès court avec le sujet, le rôle et l'expiration."""

    if not secret_key or len(secret_key.encode("utf-8")) < 32:
        raise ValueError("JWT_SECRET_KEY doit contenir au moins 32 octets.")
    if role not in {"admin", "user"}:
        raise ValueError("Le rôle du jeton doit être admin ou user.")
    if expires_minutes <= 0:
        raise ValueError("La durée du jeton doit être positive.")
    payload = {
        "sub": subject,
        "role": role,
        "exp": datetime.now(UTC) + timedelta(minutes=expires_minutes),
    }
    return jwt.encode(payload, secret_key, algorithm="HS256")


def decode_access_token(token: str, secret_key: str) -> dict[str, object]:
    """Vérifie la signature et les claims obligatoires d'un jeton."""

    if not secret_key or len(secret_key.encode("utf-8")) < 32:
        raise ValueError("JWT_SECRET_KEY doit contenir au moins 32 octets.")
    payload = jwt.decode(
        token,
        secret_key,
        algorithms=["HS256"],
        options={"require": ["exp", "sub", "role"]},
    )
    return payload
