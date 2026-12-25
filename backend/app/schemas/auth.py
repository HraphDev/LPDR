"""Contrats HTTP pour l'authentification."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class TokenResponse(BaseModel):
    """Jeton JWT transmis au client après connexion."""

    access_token: str
    token_type: str = "bearer"
    expires_in: int


class UserProfile(BaseModel):
    """Informations publiques du compte authentifié."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    role: str


class UserCreate(BaseModel):
    """Corps de création de compte par un administrateur."""

    username: str = Field(min_length=3, max_length=80)
    email: EmailStr
    password: str
    role: Literal["admin", "user"] = "user"
