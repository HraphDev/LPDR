"""Tests du regroupement de frames par IoU et du vote vidéo."""

import numpy as np

from backend.app.services.video_processor import VideoFrameProcessor
from src.core.types import PlateResult, Status


class SequentialPipeline:
    """Renvoie des résultats successifs pour deux frames synthétiques."""

    def __init__(self) -> None:
        self.index = 0
        self.outputs = [
            [PlateResult((2, 2, 12, 8), "ABC", 0.6, Status.LOW_CONFIDENCE)],
            [PlateResult((3, 2, 13, 8), "ABC", 0.9, Status.COMPLETED)],
        ]

    def process_image_with_timing(self, _frame: np.ndarray) -> tuple[list[PlateResult], int]:
        results = self.outputs[self.index]
        self.index += 1
        return results, 5


def test_processor_votes_across_frames_and_keeps_latest_box() -> None:
    """Deux boîtes proches deviennent un track et renforcent la lecture."""

    processor = VideoFrameProcessor(
        SequentialPipeline(),
        {"iou_threshold": 0.3, "max_missed_frames": 1},
        {
            "method": "confidence_weighted_frequency",
            "tie_break": "highest_individual_confidence",
        },
    )
    frame = np.zeros((12, 18, 3), dtype=np.uint8)

    result = processor.process_frames([frame, frame])

    assert result.frame_count == 2
    assert result.processing_time_ms == 10
    assert len(result.tracks) == 1
    assert result.tracks[0].track_id == 1
    assert result.tracks[0].result.plate_text == "ABC"
    assert result.tracks[0].result.confidence > 0.6
    assert result.tracks[0].result.status == Status.COMPLETED
    assert result.tracks[0].result.bbox == (3, 2, 13, 8)
    assert result.tracks[0].crop_jpeg is not None


def test_processor_handles_video_without_any_plate() -> None:
    """Une frame sans plaque donne une sortie vidéo vide."""

    class EmptyPipeline:
        def process_image_with_timing(
            self, _frame: np.ndarray
        ) -> tuple[list[PlateResult], int]:
            return [], 2

    processor = VideoFrameProcessor(
        EmptyPipeline(),
        {"iou_threshold": 0.3, "max_missed_frames": 1},
        {
            "method": "confidence_weighted_frequency",
            "tie_break": "highest_individual_confidence",
        },
    )

    result = processor.process_frames([np.zeros((10, 10, 3), dtype=np.uint8)])

    assert result.frame_count == 1
    assert result.tracks == ()
