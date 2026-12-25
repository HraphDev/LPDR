"""Integration tests for the injected ALPR pipeline."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import Mock

import numpy as np
import yaml

from src.core.types import Detection, PlateResult, RecognitionResult, Status
from src.pipeline.alpr_pipeline import ALPRPipeline
from src.pipeline.tracker import IoUTracker, intersection_over_union
from src.pipeline.video_voter import TrackVoteAggregator

VIDEO_CONFIG = yaml.safe_load(Path("configs/video.yaml").read_text(encoding="utf-8"))


def make_pipeline(detections: list[Detection], recognition: RecognitionResult) -> tuple[ALPRPipeline, Mock, Mock]:
    """Build a pipeline with detector and recognizer mocks."""
    detector = Mock()
    detector.detect.return_value = detections
    recognizer = Mock()
    recognizer.recognize.return_value = recognition
    return ALPRPipeline(detector, recognizer), detector, recognizer


def test_pipeline_returns_empty_list_when_no_plate_is_detected() -> None:
    """No detections produce no plate results."""
    pipeline, _, recognizer = make_pipeline([], RecognitionResult("", 0.0, Status.NOT_RECOGNIZED))

    assert pipeline.process_image(np.zeros((40, 60, 3), dtype=np.uint8)) == []
    recognizer.recognize.assert_not_called()


def test_pipeline_returns_one_plate_result_and_measures_latency() -> None:
    """One detection is cropped, recognized and represented by PlateResult."""
    detection = Detection((10, 8, 30, 20), 0.91)
    recognition = RecognitionResult("candidate", 0.83, Status.COMPLETED)
    pipeline, detector, recognizer = make_pipeline([detection], recognition)
    image = np.zeros((40, 60, 3), dtype=np.uint8)

    results, elapsed_ms = pipeline.process_image_with_timing(image)

    assert results == [PlateResult((10, 8, 30, 20), "candidate", 0.83, Status.COMPLETED)]
    assert elapsed_ms >= 0
    detector.detect.assert_called_once_with(image)
    crop = recognizer.recognize.call_args.args[0]
    assert crop.size > 0


def test_pipeline_processes_multiple_plates_and_preserves_low_confidence() -> None:
    """All detections are recognized independently with their own statuses."""
    detections = [Detection((2, 2, 20, 14), 0.9), Detection((30, 5, 55, 19), 0.8)]
    recognizer = Mock()
    recognizer.recognize.side_effect = [
        RecognitionResult("first", 0.92, Status.COMPLETED),
        RecognitionResult("", 0.42, Status.LOW_CONFIDENCE),
    ]
    detector = Mock()
    detector.detect.return_value = detections
    pipeline = ALPRPipeline(detector, recognizer)

    results = pipeline.process_image(np.zeros((30, 60, 3), dtype=np.uint8))

    assert [result.status for result in results] == [Status.COMPLETED, Status.LOW_CONFIDENCE]
    assert [result.bbox for result in results] == [item.bbox for item in detections]
    assert recognizer.recognize.call_count == 2


def test_pipeline_skips_recognition_for_empty_clipped_crop() -> None:
    """A detector box outside the image becomes a safe not-recognized result."""
    detection = Detection((100, 100, 120, 120), 0.8)
    pipeline, _, recognizer = make_pipeline(
        [detection], RecognitionResult("", 0.0, Status.NOT_RECOGNIZED)
    )

    result = pipeline.process_image(np.zeros((20, 20, 3), dtype=np.uint8))[0]

    assert result.status == Status.NOT_RECOGNIZED
    assert result.plate_text == ""
    recognizer.recognize.assert_not_called()


def test_intersection_over_union_handles_overlap_and_empty_boxes() -> None:
    """IoU returns the overlap ratio and safely handles degenerate boxes."""
    assert intersection_over_union((0, 0, 10, 10), (5, 0, 15, 10)) == 1 / 3
    assert intersection_over_union((0, 0, 0, 10), (0, 0, 0, 10)) == 0.0


def test_iou_tracker_reuses_id_for_overlapping_box() -> None:
    """A highly overlapping detection in the next frame keeps the same ID."""
    tracker = IoUTracker(iou_threshold=0.3, max_missed_frames=1)
    first = Detection((0, 0, 20, 10), 0.9)
    second = Detection((2, 0, 22, 10), 0.8)

    first_assignment = tracker.update([first])[0]
    second_assignment = tracker.update([second])[0]

    assert first_assignment.track_id == second_assignment.track_id
    assert second_assignment.detection == second


def test_iou_tracker_expires_missed_track_and_assigns_new_id() -> None:
    """A track is removed after the configured number of missed frames."""
    tracker = IoUTracker(iou_threshold=0.3, max_missed_frames=0)
    old_track_id = tracker.update([Detection((0, 0, 10, 10), 0.9)])[0].track_id
    tracker.update([])

    new_track_id = tracker.update([Detection((30, 0, 40, 10), 0.8)])[0].track_id

    assert new_track_id != old_track_id


def test_video_vote_prefers_confidence_weighted_frequency() -> None:
    """Repeated readings accumulate confidence-weighted support per track."""
    voter = TrackVoteAggregator(VIDEO_CONFIG["vote"])
    voter.add(3, RecognitionResult("123", 0.7, Status.COMPLETED))
    voter.add(3, RecognitionResult("123", 0.8, Status.COMPLETED))
    voter.add(3, RecognitionResult("128", 0.9, Status.COMPLETED))

    result = voter.finalize(3)

    assert result.text == "123"
    assert result.status == Status.COMPLETED
    assert result.confidence == (0.7**2 + 0.8**2) / (0.7 + 0.8)


def test_video_vote_returns_not_recognized_without_usable_readings() -> None:
    """Empty and not-recognized frame results cannot create a plate string."""
    voter = TrackVoteAggregator(VIDEO_CONFIG["vote"])
    voter.add(1, RecognitionResult("", 0.0, Status.NOT_RECOGNIZED))

    assert voter.finalize(1) == RecognitionResult("", 0.0, Status.NOT_RECOGNIZED)
    assert voter.finalize_all() == {1: RecognitionResult("", 0.0, Status.NOT_RECOGNIZED)}


def test_video_vote_uses_confidence_to_break_weight_ties() -> None:
    """Tied weighted support is resolved by the strongest individual reading."""
    voter = TrackVoteAggregator(VIDEO_CONFIG["vote"])
    voter.add(2, RecognitionResult("111", 0.2, Status.LOW_CONFIDENCE))
    voter.add(2, RecognitionResult("111", 0.6, Status.LOW_CONFIDENCE))
    voter.add(2, RecognitionResult("222", 0.4, Status.LOW_CONFIDENCE))
    voter.add(2, RecognitionResult("222", 0.4, Status.LOW_CONFIDENCE))

    assert voter.finalize(2).text == "111"
    assert voter.finalize_all()[2].status == Status.LOW_CONFIDENCE
