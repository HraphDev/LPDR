"""Tests de validation de taille, MIME et décodage d'image."""

import asyncio
from io import BytesIO

import cv2
import numpy as np
import pytest
from fastapi import HTTPException, UploadFile
from starlette.datastructures import Headers

from backend.app.api.file_validation import decode_image, read_upload_bytes
from backend.app.core.config import UploadConfig


def make_upload(content: bytes, content_type: str) -> UploadFile:
    """Construit un UploadFile de test en mémoire."""

    return UploadFile(
        filename="upload.bin",
        file=BytesIO(content),
        headers=Headers({"content-type": content_type}),
    )


def test_read_upload_accepts_allowed_image_and_decodes_it() -> None:
    """Une image PNG sous la limite est lue et décodée en pixels."""

    success, encoded = cv2.imencode(".png", np.zeros((8, 12, 3), dtype=np.uint8))
    assert success
    payload = encoded.tobytes()
    upload = make_upload(payload, "image/png")
    config = UploadConfig(max_bytes=len(payload) + 2, allowed_content_types=["image/png"])

    actual = asyncio.run(read_upload_bytes(upload, config, "image"))

    assert actual == payload
    assert decode_image(actual).shape == (8, 12, 3)


@pytest.mark.parametrize(
    ("content", "content_type", "max_bytes", "expected_status"),
    [
        (b"video", "video/mp4", 100, 415),
        (b"0123456789", "image/png", 4, 413),
        (b"", "image/png", 10, 400),
    ],
)
def test_read_upload_rejects_wrong_type_oversize_or_empty(
    content: bytes,
    content_type: str,
    max_bytes: int,
    expected_status: int,
) -> None:
    """Les conditions d'entrée incorrectes reçoivent le code HTTP attendu."""

    upload = make_upload(content, content_type)
    config = UploadConfig(max_bytes=max_bytes, allowed_content_types=["image/png"])

    with pytest.raises(HTTPException) as exc_info:
        asyncio.run(read_upload_bytes(upload, config, "image"))

    assert exc_info.value.status_code == expected_status


def test_decode_image_rejects_corrupt_payload() -> None:
    """Un contenu non décodable est rejeté avant l'inférence."""

    with pytest.raises(HTTPException) as exc_info:
        decode_image(b"this is not an image")

    assert exc_info.value.status_code == 400
