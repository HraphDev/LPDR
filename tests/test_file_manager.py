"""Tests MinIO avec un client simulé."""

from unittest.mock import MagicMock

import pytest
from minio.error import S3Error

from src.storage.file_manager import FileManager


def test_upload_creates_bucket_and_writes_bytes() -> None:
    """L'objet est envoyé dans le bucket avec son type MIME."""

    client = MagicMock()
    client.bucket_exists.return_value = False
    client.put_object.return_value.etag = "etag-test"
    manager = FileManager("", "", "", "plates", client=client)

    etag = manager.upload_bytes("uploads/id/image.jpg", b"image-bytes", "image/jpeg")

    assert etag == "etag-test"
    client.make_bucket.assert_called_once_with("plates")
    args, kwargs = client.put_object.call_args
    assert args[:2] == ("plates", "uploads/id/image.jpg")
    assert args[2].read() == b"image-bytes"
    assert kwargs == {"length": 11, "content_type": "image/jpeg"}


def test_download_closes_minio_response() -> None:
    """Le corps est lu puis la réponse MinIO est libérée."""

    response = MagicMock()
    response.read.return_value = b"video-bytes"
    client = MagicMock()
    client.get_object.return_value = response
    manager = FileManager("", "", "", "plates", client=client)

    assert manager.download_bytes("uploads/id/video.mp4") == b"video-bytes"
    response.close.assert_called_once_with()
    response.release_conn.assert_called_once_with()


def test_upload_tolerates_two_first_writers_creating_bucket() -> None:
    """Une création concurrente du même bucket n'échoue pas l'upload."""

    client = MagicMock()
    client.bucket_exists.return_value = False
    client.make_bucket.side_effect = S3Error(
        MagicMock(),
        "BucketAlreadyOwnedByYou",
        "bucket exists",
        None,
        None,
        None,
    )
    client.put_object.return_value.etag = "etag-test"
    manager = FileManager("", "", "", "plates", client=client)

    assert manager.upload_bytes("uploads/id/image.jpg", b"data", "image/jpeg") == "etag-test"


@pytest.mark.parametrize("key", ["", "/root/file.jpg", "a/../b", "a\\b"])
def test_object_key_rejects_absolute_or_unsafe_segments(key: str) -> None:
    """Les clés ne peuvent pas sortir de l'espace objet attendu."""

    manager = FileManager("", "", "", "plates", client=MagicMock())

    with pytest.raises(ValueError):
        manager.delete_object(key)
