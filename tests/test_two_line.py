"""Tests de la remise sur une ligne des plaques à deux lignes."""

import cv2
import numpy as np

from src.pipeline.two_line import TwoLineFlattener

SETTINGS = {
    "max_aspect_ratio": 2.5,
    "separator_band": [0.35, 0.65],
    "min_separator_darkness": 0.6,
    "inner_margin": 0.1,
    "min_row_fraction": 0.25,
}


def _two_line_plate() -> np.ndarray:
    plate = np.full((100, 180, 3), 235, dtype=np.uint8)
    cv2.line(plate, (0, 50), (179, 50), (20, 20, 20), 3)
    cv2.putText(plate, "A 33", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 0), 2)
    cv2.putText(plate, "1148", (40, 90), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 0), 2)
    return plate


def test_two_line_plate_is_rejoined_bottom_then_top() -> None:
    plate = _two_line_plate()
    flattener = TwoLineFlattener(SETTINGS)
    row = flattener.separator_row(plate)
    assert row is not None and 48 <= row <= 52
    line = flattener.flatten(plate)
    assert line is not None
    assert line.shape[0] < plate.shape[0]
    assert line.shape[1] / line.shape[0] > 2.5
    bottom = plate[row + 2:]
    np.testing.assert_array_equal(line[:, : bottom.shape[1]], cv2.resize(bottom, (bottom.shape[1], line.shape[0])))


def test_single_line_plate_is_left_untouched() -> None:
    plate = np.full((40, 190, 3), 235, dtype=np.uint8)
    cv2.line(plate, (0, 20), (189, 20), (0, 0, 0), 3)
    assert TwoLineFlattener(SETTINGS).flatten(plate) is None


def test_square_plate_without_bar_is_left_untouched() -> None:
    plate = np.full((100, 180, 3), 235, dtype=np.uint8)
    cv2.putText(plate, "8", (70, 70), cv2.FONT_HERSHEY_SIMPLEX, 2.0, (0, 0, 0), 4)
    assert TwoLineFlattener(SETTINGS).flatten(plate) is None


def test_bar_too_close_to_an_edge_is_ignored() -> None:
    plate = np.full((100, 180, 3), 235, dtype=np.uint8)
    cv2.line(plate, (0, 36), (179, 36), (0, 0, 0), 3)
    settings = {**SETTINGS, "min_row_fraction": 0.4}
    assert TwoLineFlattener(settings).flatten(plate) is None


class _StubRecognizer:
    """Lecteur simulé : lit la plaque recollée, pas la plaque brute."""

    def __init__(self, recognizer_cls, flattener) -> None:
        self.calls = []
        self.recognizer = recognizer_cls.__new__(recognizer_cls)
        self.recognizer.two_line = flattener
        self.recognizer.third_reader = None
        self.recognizer.ma_plate = None

    def install(self, results):
        from src.core.types import RecognitionResult

        def fake(crop, readings=None):
            self.calls.append(crop.shape)
            return results[len(self.calls) - 1]

        self.recognizer._recognize_crop = fake
        return RecognitionResult


def test_second_try_only_when_first_read_fails() -> None:
    from src.core.types import RecognitionResult, Status
    from src.pipeline.svm_recognizer import SVMRecognizer

    plate = _two_line_plate()
    stub = _StubRecognizer(SVMRecognizer, TwoLineFlattener(SETTINGS))
    stub.install([RecognitionResult("1148a33", 0.9, Status.COMPLETED)])
    assert stub.recognizer.recognize(plate).text == "1148a33"
    assert len(stub.calls) == 1

    stub = _StubRecognizer(SVMRecognizer, TwoLineFlattener(SETTINGS))
    stub.install([
        RecognitionResult("", 0.1, Status.NOT_RECOGNIZED),
        RecognitionResult("1148a33", 0.9, Status.COMPLETED),
    ])
    assert stub.recognizer.recognize(plate).status == Status.COMPLETED
    assert len(stub.calls) == 2 and stub.calls[1][0] < plate.shape[0]

    stub = _StubRecognizer(SVMRecognizer, TwoLineFlattener(SETTINGS))
    stub.install([
        RecognitionResult("", 0.4, Status.LOW_CONFIDENCE),
        RecognitionResult("", 0.2, Status.LOW_CONFIDENCE),
    ])
    first = stub.recognizer.recognize(plate)
    assert first.status == Status.LOW_CONFIDENCE and first.confidence == 0.4
