"""Tests d'ouverture et de lecture initiale d'une vidéo uploadée."""

import cv2
import numpy as np
import pytest
from fastapi import HTTPException

from backend.app.api.file_validation import validate_video
from backend.app.tasks.video import _iter_video_frames


def _create_avi(path, frame_count: int = 1) -> bytes:
    writer = cv2.VideoWriter(
        str(path),
        cv2.VideoWriter_fourcc(*"MJPG"),
        5.0,
        (32, 24),
    )
    if not writer.isOpened():
        pytest.skip("Le build OpenCV courant ne fournit pas le codec MJPG.")
    for _ in range(frame_count):
        writer.write(np.zeros((24, 32, 3), dtype=np.uint8))
    writer.release()
    return path.read_bytes()


def test_valid_video_decodes_first_frame(tmp_path) -> None:
    """Une vidéo locale correctement encodée passe la validation."""

    content = _create_avi(tmp_path / "valid.avi")

    validate_video(
        content,
        "video/x-msvideo",
        max_duration_seconds=1,
        max_frames=5,
        temp_dir=tmp_path,
    )


def test_corrupt_video_is_rejected(tmp_path) -> None:
    """Un contenu annoncé comme vidéo mais non décodable est rejeté."""

    with pytest.raises(HTTPException) as exc_info:
        validate_video(
            b"not-a-video",
            "video/x-msvideo",
            max_duration_seconds=1,
            max_frames=5,
            temp_dir=tmp_path,
        )

    assert exc_info.value.status_code == 400


def test_video_exceeding_frame_limit_is_rejected(tmp_path) -> None:
    """Reject a valid clip whose declared frame count exceeds configuration."""

    content = _create_avi(tmp_path / "too-many-frames.avi", frame_count=4)

    with pytest.raises(HTTPException) as exc_info:
        validate_video(
            content,
            "video/x-msvideo",
            max_duration_seconds=10,
            max_frames=3,
            temp_dir=tmp_path,
        )

    assert exc_info.value.status_code == 413


def test_video_exceeding_duration_limit_is_rejected(tmp_path) -> None:
    """Reject a valid clip whose declared duration exceeds configuration."""

    content = _create_avi(tmp_path / "too-long.avi", frame_count=10)

    with pytest.raises(HTTPException) as exc_info:
        validate_video(
            content,
            "video/x-msvideo",
            max_duration_seconds=1,
            max_frames=20,
            temp_dir=tmp_path,
        )

    assert exc_info.value.status_code == 413


def test_worker_enforces_frame_limit_while_streaming(tmp_path) -> None:
    """Enforce the hard frame cap even when only worker decoding is considered."""

    path = tmp_path / "worker-frame-cap.avi"
    _create_avi(path, frame_count=4)

    with pytest.raises(ValueError, match="limite de 3 frames"):
        list(_iter_video_frames(path, max_duration_seconds=10, max_frames=3))
