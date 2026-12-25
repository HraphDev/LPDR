"""Base déclarative commune aux modèles SQLAlchemy."""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Métadonnées déclaratives des tables du backend."""
