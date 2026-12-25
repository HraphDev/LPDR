"""Tests du nom de province affiché avec une plaque."""

import pytest

from backend.app.province import _provinces, province_name
from backend.app.schemas.detection import PlateDetectionResponse
from backend.app.schemas.history import HistoryDetection


def test_list_covers_codes_1_to_89() -> None:
    assert sorted(_provinces()) == list(range(1, 90))
    assert all(isinstance(name, str) and name for name in _provinces().values())


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("80171أ13", "Casablanca – Sidi Bernoussi"),
        ("68418ب1", "Rabat"),
        ("1148أ33", "Agadir – Ida Ou Tanane"),
        ("12345أ89", "Lagouira"),
        ("12345أ90", None),
        ("12345أ0", None),
        ("12345", None),
        ("", None),
    ],
)
def test_province_name(text: str, expected: str | None) -> None:
    assert province_name(text) == expected


def test_province_is_part_of_api_responses() -> None:
    plate = PlateDetectionResponse(
        text="54895ب40", confidence=0.9, bounding_box=(0, 0, 1, 1), status="completed"
    )
    assert plate.model_dump()["province"] == "Tanger – Asilah"
    unread = HistoryDetection(id=1, plate_text="", confidence=0.1, bbox={}, status="low_confidence")
    assert unread.model_dump()["province"] is None
