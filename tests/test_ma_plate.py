"""Tests de la coupe après le code « MA » (sans charger de modèle)."""

from pathlib import Path

import cv2
import numpy as np

from ml.ocr.nuqta import confirm_by_field
from src.core.types import RecognitionResult, Status
from src.pipeline.ma_plate import MaPlateCutter, split_ma_prefix
from src.pipeline.svm_recognizer import SVMRecognizer
from src.pipeline.validator import PlateValidator

ROOT = Path(__file__).resolve().parents[1]
SETTINGS = {"bar_band": [0.12, 0.30], "min_bar_darkness": 0.65}
REFUSED = RecognitionResult("", 0.1, Status.LOW_CONFIDENCE)


def _plate(bar: bool = True) -> np.ndarray:
    plate = np.full((40, 200, 3), 235, dtype=np.uint8)
    if bar:
        cv2.line(plate, (36, 4), (36, 36), (0, 0, 0), 2)
    return plate


def test_ma_prefix_needs_digits_after_it() -> None:
    assert split_ma_prefix("MA80171") == (True, "80171")
    assert split_ma_prefix("| MA | 80171 | A | 13") == (True, "80171 | A | 13")
    for text in ["80171 | A | 13", "MA", "A 80171", ""]:
        assert split_ma_prefix(text) == (False, text)


def test_cut_starts_right_after_the_bar() -> None:
    rest = MaPlateCutter(SETTINGS).cut(_plate())
    assert rest is not None and 160 <= rest.shape[1] <= 163
    assert rest.min() == 235
    assert MaPlateCutter(SETTINGS).cut(_plate(bar=False)) is None


class _Third:
    def __init__(self, text: str) -> None:
        self.text = text

    def read(self, _crop):
        return self.text

    def confirm(self, text, svm, crnn):
        return confirm_by_field(text, svm, crnn, {"A": "a", "أ": "a"})


def _read(text: str, svm: list[str], crnn: list[str]) -> tuple[RecognitionResult, int]:
    recognizer = SVMRecognizer.__new__(SVMRecognizer)
    recognizer.two_line, recognizer.ma_plate = None, MaPlateCutter(SETTINGS)
    recognizer.third_reader = _Third(text)
    recognizer.validator = PlateValidator(ROOT / "configs/plate_formats.yaml", ROOT / "configs/character_classes.yaml")
    widths = []

    def fake(crop, store=None):
        widths.append(crop.shape[1])
        if len(widths) == 2:
            store.update(svm=(svm, 0.2), crnn=(crnn, 0.6))
        return REFUSED

    recognizer._recognize_crop = fake
    return recognizer.recognize(_plate()), len(widths)


def test_ma_is_ignored_and_each_part_needs_two_readers() -> None:
    crnn = [*"80171", "a", *"13"]
    result, reads = _read("MA80171", [*"8017", "a", *"13"], crnn)
    assert (result.text, result.status, reads) == ("80171أ13", Status.COMPLETED, 2)
    # Lettre lue par un seul lecteur : le « A » de « MA » ne la confirme pas.
    assert _read("MA80171", [*"80171", "b", *"13"], crnn)[0] is REFUSED
    assert _read("MA80171", [*"80171", "a", *"3"], crnn)[0] is REFUSED


def test_no_cut_without_ma_and_serial_must_match() -> None:
    crnn = [*"80171", "a", *"13"]
    assert _read("80171", crnn, crnn) == (REFUSED, 1)
    assert _read("MA180171", crnn, crnn)[0] is REFUSED
