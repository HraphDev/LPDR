"""Tests de création du schéma relationnel backend."""

from sqlalchemy import inspect
from sqlalchemy.orm import Session

from backend.app.database.base import Base
from backend.app.database.session import create_database_engine
from backend.app.models import Detection, MediaFile, ModelVersion, ProcessingJob, User


def test_all_phase_four_tables_create_in_sqlite() -> None:
    """Les cinq tables prévues peuvent être créées sur une base de test."""

    engine = create_database_engine("sqlite://")
    Base.metadata.create_all(engine)

    table_names = set(inspect(engine).get_table_names())
    assert table_names == {
        "users",
        "media_files",
        "detections",
        "processing_jobs",
        "model_versions",
    }
    engine.dispose()


def test_models_link_uploads_and_detection_results() -> None:
    """Les relations utilisateur, média et détection sont reliées."""

    engine = create_database_engine("sqlite://")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        user = User(
            username="tester",
            email="tester@example.test",
            password_hash="hashed-password",
            role="user",
        )
        media = MediaFile(
            filename="sample.jpg",
            object_key="uploads/test/sample.jpg",
            media_type="image",
            content_type="image/jpeg",
            size_bytes=128,
            owner=user,
        )
        media.detections.append(
            Detection(
                plate_text="",
                confidence=0.0,
                bbox={"x1": 1, "y1": 2, "x2": 3, "y2": 4},
                status="not_recognized",
            )
        )
        media.processing_jobs.append(ProcessingJob(job_status="completed"))
        session.add_all([media, ModelVersion(model_name="svm", version="v1")])
        session.commit()

        assert media.id > 0
        assert media.owner.username == "tester"
        assert media.detections[0].media_id == media.id
        assert media.processing_jobs[0].job_status == "completed"

    engine.dispose()
