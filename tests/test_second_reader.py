"""EasyOCR second lecteur : remise en ordre mécanique des champs et régions, sans deviner de caractère."""

from pathlib import Path

import yaml

from ml.ocr import second_reader as sr

CLASSES = yaml.safe_load(Path("configs/character_classes.yaml").read_text(encoding="utf-8"))["classes"]
TABLE = sr.display_to_code(CLASSES)


def test_rtl_fragment_fields_are_put_back_left_to_right() -> None:
    assert sr.plate_codes([(0.0, "40ب5935")], TABLE) == list("5935") + ["b"] + list("40")
    assert sr.plate_codes([(0.0, "79248")], TABLE) == list("79248")


def test_separator_like_alef_dropped_but_unknown_character_rejects() -> None:
    assert sr.plate_codes([(0.0, "14أا27870")], TABLE) == list("27870") + ["a"] + list("14")
    assert sr.plate_codes([(0.0, "12x34")], TABLE) is None


def test_arabic_indic_digits_and_fragment_order() -> None:
    assert sr.tokens("٤٥", TABLE) == ["4", "5"]
    assert sr.plate_codes([(200.0, "40"), (10.0, "5935")], TABLE) == list("593540")


def test_field_regions_surround_the_single_letter() -> None:
    boxes = [[10, 5, 20, 35], [22, 5, 32, 35], [50, 5, 62, 35], [80, 5, 90, 35]]
    regions = sr.field_regions(boxes, ["1", "2", "b", "4"], 120, 40)
    assert [kind for kind, _ in regions] == ["digits", "letter", "digits"]
    assert regions[0][1][0] == 0 and regions[2][1][1] == 120
    assert sr.field_regions(boxes, ["1", "2", "3", "4"], 120, 40) is None
