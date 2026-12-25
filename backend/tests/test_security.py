"""Tests des fonctions d'authentification backend."""

from datetime import UTC, datetime, timedelta

import jwt
import pytest

from backend.app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)

JWT_TEST_KEY = "test-key-that-is-at-least-thirty-two-bytes-long"


def test_password_hash_is_verified_without_storing_plaintext() -> None:
    """Le mot de passe est haché et seul le hash valide."""

    password_hash = hash_password("correct horse battery staple")

    assert password_hash != "correct horse battery staple"
    assert verify_password("correct horse battery staple", password_hash)
    assert not verify_password("incorrect", password_hash)


def test_access_token_contains_required_identity_claims() -> None:
    """Le jeton signé expose le sujet et le rôle à la validation."""

    token = create_access_token("user-42", "admin", JWT_TEST_KEY, 15)

    assert decode_access_token(token, JWT_TEST_KEY) == {
        "sub": "user-42",
        "role": "admin",
        "exp": pytest.approx(
            datetime.now(UTC).timestamp() + timedelta(minutes=15).total_seconds(),
            abs=2,
        ),
    }


def test_access_token_rejects_wrong_secret_and_expired_claim() -> None:
    """La signature invalide et l'expiration sont refusées."""

    token = create_access_token("user-42", "user", JWT_TEST_KEY, 15)
    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token(token, "another-test-key-that-is-over-thirty-two-bytes")

    expired = jwt.encode(
        {
            "sub": "user-42",
            "role": "user",
            "exp": datetime.now(UTC) - timedelta(seconds=1),
        },
        JWT_TEST_KEY,
        algorithm="HS256",
    )
    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(expired, JWT_TEST_KEY)


def test_access_token_requires_strong_secret_and_known_role() -> None:
    """Une clé trop courte ou un rôle arbitraire ne peuvent pas signer un jeton."""

    with pytest.raises(ValueError):
        create_access_token("user-42", "user", "short", 15)
    with pytest.raises(ValueError):
        create_access_token("user-42", "root", JWT_TEST_KEY, 15)
