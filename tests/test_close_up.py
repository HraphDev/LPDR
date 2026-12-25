"""Tests du deuxième cadrage pour une photo prise de très près (détecteur et lecteur simulés)."""

import numpy as np

from src.core.types import Detection, RecognitionResult, Status
from src.pipeline.alpr_pipeline import ALPRPipeline

SETTINGS = {"enabled": True, "min_width_ratio": 0.4, "margin_ratio": 0.5, "min_width_gain": 1.15}
IMAGE = np.zeros((100, 200, 3), dtype=np.uint8)
READ = RecognitionResult("65528أ8", 0.6, Status.COMPLETED)
REFUSED = RecognitionResult("", 0.1, Status.NOT_RECOGNIZED)


class _Detector:
    def __init__(self, first, second) -> None:
        self.answers, self.shapes = [first, second], []

    def detect(self, image):
        self.shapes.append(image.shape[:2])
        return [Detection(bbox=box, confidence=0.8) for box in self.answers[len(self.shapes) - 1]]


class _Recognizer:
    def __init__(self, *results) -> None:
        self.results = list(results)

    def recognize(self, _crop):
        return self.results.pop(0)


def _run(first, second, *results, settings=SETTINGS):
    detector = _Detector(first, second)
    output = ALPRPipeline(detector, _Recognizer(*results), close_up=settings).process_image(IMAGE)
    return output, detector.shapes


def test_whole_plate_replaces_the_cut_box_and_stays_inside_the_photo() -> None:
    output, shapes = _run([(0, 0, 110, 80)], [(90, 40, 310, 140)], REFUSED, READ)
    assert shapes == [(100, 200), (200, 400)]
    assert [(item.bbox, item.plate_text) for item in output] == [((0, 0, 200, 90), "65528أ8")]


def test_first_result_is_kept_when_second_framing_reads_nothing() -> None:
    output, shapes = _run([(0, 0, 110, 80)], [(90, 40, 310, 140)], REFUSED, REFUSED)
    assert len(shapes) == 2 and [item.bbox for item in output] == [(0, 0, 110, 80)]


CUT = RecognitionResult("6552أ8", 0.6, Status.COMPLETED)


def test_plate_already_read_changes_only_for_a_clearly_wider_box() -> None:
    wider, similar = [(90, 40, 310, 140)], [(100, 50, 220, 130)]
    assert [item.plate_text for item in _run([(0, 0, 110, 80)], wider, CUT, READ)[0]] == ["65528أ8"]
    assert [item.plate_text for item in _run([(0, 0, 110, 80)], wider, CUT, REFUSED)[0]] == ["6552أ8"]
    assert [item.plate_text for item in _run([(0, 0, 110, 80)], similar, CUT)[0]] == ["6552أ8"]


def test_piece_of_a_read_plate_is_dropped_but_another_plate_is_kept() -> None:
    output, _ = _run([(0, 0, 120, 40), (30, 0, 110, 40), (130, 60, 190, 90)], [], READ, CUT, REFUSED)
    assert [item.bbox for item in output] == [(0, 0, 120, 40), (130, 60, 190, 90)]


def test_no_second_framing_when_small_empty_or_disabled() -> None:
    assert len(_run([(0, 0, 60, 20)], [], REFUSED)[1]) == 1
    assert _run([], []) == ([], [(100, 200)])
    assert len(_run([(0, 0, 110, 80)], [], REFUSED, settings=None)[1]) == 1
