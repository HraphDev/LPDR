"""Tests du départage par Nuqta (sans charger le modèle)."""

from pathlib import Path

import numpy as np
import yaml

from ml.ocr.nuqta import confirm_by_field, letter_table, plate_codes, tie_break
from src.core.types import RecognitionResult, Status
from src.pipeline.svm_recognizer import SVMRecognizer
from src.pipeline.validator import PlateValidator

ROOT = Path(__file__).resolve().parents[1]
LETTERS = letter_table(yaml.safe_load((ROOT / "configs/character_classes.yaml").read_text(encoding="utf-8"))["classes"])


def test_both_reading_directions_and_arabic_digits() -> None:
    expected = [*"75975", "b", *"40"]
    assert expected in plate_codes("40 | ب | 75975", LETTERS)
    assert expected in plate_codes("75975ب40", LETTERS)
    assert expected in plate_codes("٧٥٩٧٥ ب ٤٠", LETTERS)
    assert [*"123", "h", *"4"] in plate_codes("123 هـ 4", LETTERS)


def test_unusable_text_is_rejected() -> None:
    for text in ["", "75975", "75975 س 40", "MA 80171 أ 13", "75975 ب ب 40", "المغرب 12 ب 3"]:
        assert plate_codes(text, LETTERS) == []


def test_model_can_only_confirm_one_of_our_readings() -> None:
    svm, crnn = [*"8618", "a", *"11"], [*"8818", "a", *"11"]
    assert tie_break("11 | أ | 8818", [svm, crnn], LETTERS) == crnn
    assert tie_break("11 | أ | 8318", [svm, crnn], LETTERS) is None
    assert tie_break("11 | أ | 8818", [None, None], LETTERS) is None


def test_each_field_needs_a_second_reader() -> None:
    svm, crnn = [*"8625", "a", *"54"], [*"8825", "a", *"54"]
    assert confirm_by_field("8825", svm, crnn, LETTERS) == crnn
    assert confirm_by_field("8325", svm, crnn, LETTERS) is None
    assert confirm_by_field("8825", svm, [*"8825", "a", *"14"], LETTERS) is None
    assert confirm_by_field("8825", None, crnn, LETTERS) is None
    assert confirm_by_field("8825 | أ | 54", None, crnn, LETTERS) == crnn
    assert confirm_by_field("", svm, crnn, LETTERS) is None
    assert confirm_by_field("40", None, [*"40", "a", *"40"], LETTERS) is None


class _ThirdReader:
    def __init__(self, kept) -> None:
        self.kept, self.calls = kept, 0

    def read(self, _crop):
        self.calls += 1
        return ""

    def confirm(self, _text, _svm, _crnn):
        return self.kept


def _recognizer(first: RecognitionResult, readings: dict, kept) -> tuple[SVMRecognizer, _ThirdReader]:
    recognizer = SVMRecognizer.__new__(SVMRecognizer)
    third = _ThirdReader(kept)
    recognizer.two_line, recognizer.ma_plate, recognizer.third_reader = None, None, third
    recognizer.validator = PlateValidator(ROOT / "configs/plate_formats.yaml", ROOT / "configs/character_classes.yaml")

    def fake(_crop, store=None):
        store.update(readings)
        return first

    recognizer._recognize_crop = fake
    return recognizer, third


def test_third_reader_is_asked_only_about_refused_plates() -> None:
    crop = np.zeros((20, 80, 3), dtype=np.uint8)
    codes = [*"8825", "a", *"54"]
    readings = {"svm": ([*"8625", "a", *"54"], 0.4), "crnn": (codes, 0.9)}
    read = RecognitionResult("x", 0.8, Status.COMPLETED)
    refused = RecognitionResult("", 0.4, Status.LOW_CONFIDENCE)

    recognizer, third = _recognizer(read, readings, codes)
    assert recognizer.recognize(crop) is read and third.calls == 0

    recognizer, third = _recognizer(refused, readings, codes)
    result = recognizer.recognize(crop)
    assert (result.text, result.confidence, result.status) == ("8825أ54", 0.9, Status.COMPLETED)

    recognizer, _ = _recognizer(refused, readings, None)
    assert recognizer.recognize(crop) is refused

    recognizer, third = _recognizer(refused, {}, codes)
    assert recognizer.recognize(crop) is refused and third.calls == 0
