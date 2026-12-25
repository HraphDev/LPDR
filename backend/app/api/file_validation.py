"""Validation des fichiers entrants avant stockage ou inférence."""

import math
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Literal

import cv2
import numpy as np
from fastapi import HTTPException, UploadFile, status

from backend.app.core.config import UploadConfig


async def read_upload_bytes(
    upload: UploadFile,
    config: UploadConfig,
    media_kind: Literal["image", "video"],
) -> bytes:
    """Vérifie le MIME annoncé et lit au plus la taille maximale plus un octet."""

    content_type = (upload.content_type or "").split(";", maxsplit=1)[0].strip().lower()
    if content_type not in config.allowed_content_types or not content_type.startswith(
        f"{media_kind}/"
    ):
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Type de fichier {media_kind} non pris en charge.",
        )
    content = await upload.read(config.max_bytes + 1)
    if len(content) > config.max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail="La taille maximale du fichier est dépassée.",
        )
    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Le fichier est vide.",
        )
    return content


def decode_image(content: bytes) -> np.ndarray:
    """Décode les octets image et rejette les fichiers corrompus."""

    encoded = np.frombuffer(content, dtype=np.uint8)
    image = cv2.imdecode(encoded, cv2.IMREAD_COLOR)
    if image is None or image.size == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Le fichier reçu n'est pas une image décodable.",
        )
    return image


def validate_video(
    content: bytes,
    content_type: str,
    *,
    max_duration_seconds: float,
    max_frames: int,
    temp_dir: Path | None = None,
) -> None:
    """Reject unreadable videos and videos exceeding configured metadata limits."""
    if not math.isfinite(max_duration_seconds) or max_duration_seconds <= 0 or max_frames <= 0:
        raise ValueError("Les limites vidéo doivent être des nombres positifs.")

    suffixes = {
        "video/mp4": ".mp4",
        "video/quicktime": ".mov",
        "video/webm": ".webm",
        "video/x-msvideo": ".avi",
    }
    destination = temp_dir or Path(__file__).resolve().parents[3] / "data/processed/backend_tmp"
    destination.mkdir(parents=True, exist_ok=True)
    temp_path: Path | None = None
    capture: cv2.VideoCapture | None = None
    try:
        with NamedTemporaryFile(
            mode="wb",
            suffix=suffixes.get(content_type, ".video"),
            dir=destination,
            delete=False,
        ) as temporary_file:
            temporary_file.write(content)
            temp_path = Path(temporary_file.name)
        capture = cv2.VideoCapture(str(temp_path))
        if not capture.isOpened():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Le fichier vidéo est corrompu ou illisible.",
            )
        frame_count = capture.get(cv2.CAP_PROP_FRAME_COUNT)
        fps = capture.get(cv2.CAP_PROP_FPS)
        if math.isfinite(frame_count) and frame_count > max_frames:
            raise HTTPException(
                status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                detail=f"La vidéo dépasse la limite de {max_frames} frames.",
            )
        if math.isfinite(frame_count) and math.isfinite(fps) and frame_count > 0 and fps > 0:
            duration = frame_count / fps
            if duration > max_duration_seconds:
                raise HTTPException(
                    status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                    detail=f"La vidéo dépasse la durée maximale de {max_duration_seconds:g} secondes.",
                )
        success, frame = capture.read()
        if not success or frame is None or frame.size == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Le fichier vidéo est corrompu ou illisible.",
            )
    finally:
        if capture is not None:
            capture.release()
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)
