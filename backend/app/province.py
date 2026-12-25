"""Préfecture ou province d'immatriculation déduite du code de fin de plaque."""

import re
from functools import lru_cache
from pathlib import Path

import yaml

_CONFIG = Path(__file__).resolve().parents[2] / "configs/province_codes.yaml"
_CODE = re.compile(r"[^0-9]([0-9]{1,2})$")


@lru_cache(maxsize=1)
def _provinces() -> dict[int, str]:
    """Charge la liste une seule fois."""

    return yaml.safe_load(_CONFIG.read_text(encoding="utf-8"))["provinces"]


def province_name(plate_text: str) -> str | None:
    """Renvoie le nom associé au code, ou None si la plaque n'est pas lue ou le code inconnu."""

    match = _CODE.search(plate_text)
    return _provinces().get(int(match.group(1))) if match else None
