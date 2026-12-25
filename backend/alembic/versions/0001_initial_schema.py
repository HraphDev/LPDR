"""Création des tables initiales du backend.

Revision ID: 0001_initial
Revises:
Create Date: 2026-12-17
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001_initial"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Crée les cinq tables et les index utiles aux recherches."""

    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("username", sa.String(length=80), nullable=False),
        sa.Column("email", sa.String(length=320), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("role", sa.String(length=16), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.CheckConstraint("role IN ('admin', 'user')", name="ck_users_role"),
        sa.UniqueConstraint("username"),
        sa.UniqueConstraint("email"),
    )
    op.create_table(
        "media_files",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("filename", sa.String(length=255), nullable=False),
        sa.Column("object_key", sa.String(length=512), nullable=False),
        sa.Column("media_type", sa.String(length=16), nullable=False),
        sa.Column("content_type", sa.String(length=127), nullable=False),
        sa.Column("size_bytes", sa.Integer(), nullable=False),
        sa.Column("processing_time_ms", sa.Integer(), nullable=True),
        sa.Column(
            "upload_date",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "media_type IN ('image', 'video')", name="ck_media_files_media_type"
        ),
        sa.CheckConstraint("size_bytes > 0", name="ck_media_files_size_positive"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="RESTRICT"),
        sa.UniqueConstraint("object_key"),
    )
    op.create_index("ix_media_files_user_id", "media_files", ["user_id"])
    op.create_index("ix_media_files_upload_date", "media_files", ["upload_date"])

    op.create_table(
        "detections",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("media_id", sa.Integer(), nullable=False),
        sa.Column("track_id", sa.String(length=64), nullable=True),
        sa.Column("plate_text", sa.String(length=64), nullable=False),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("crop_object_key", sa.String(length=512), nullable=True),
        sa.Column("bbox", sa.JSON(), nullable=False),
        sa.Column(
            "timestamp",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.CheckConstraint(
            "status IN ('completed', 'low_confidence', 'not_recognized', "
            "'no_plate_detected')",
            name="ck_detections_status",
        ),
        sa.CheckConstraint(
            "confidence >= 0.0 AND confidence <= 1.0",
            name="ck_detections_confidence_range",
        ),
        sa.ForeignKeyConstraint(["media_id"], ["media_files.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_detections_media_id", "detections", ["media_id"])
    op.create_index("ix_detections_track_id", "detections", ["track_id"])

    op.create_table(
        "processing_jobs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("media_id", sa.Integer(), nullable=False),
        sa.Column("celery_task_id", sa.String(length=64), nullable=True),
        sa.Column("job_status", sa.String(length=16), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("error_message", sa.String(length=1000), nullable=True),
        sa.CheckConstraint(
            "job_status IN ('pending', 'running', 'completed', 'failed')",
            name="ck_processing_jobs_status",
        ),
        sa.ForeignKeyConstraint(["media_id"], ["media_files.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_processing_jobs_media_id", "processing_jobs", ["media_id"])
    op.create_index(
        "ix_processing_jobs_job_status", "processing_jobs", ["job_status"]
    )

    op.create_table(
        "model_versions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("model_name", sa.String(length=100), nullable=False),
        sa.Column("version", sa.String(length=80), nullable=False),
        sa.Column("metrics", sa.JSON(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.UniqueConstraint(
            "model_name", "version", name="uq_model_versions_name_version"
        ),
    )


def downgrade() -> None:
    """Supprime les tables dans l'ordre inverse des dépendances."""

    op.drop_table("model_versions")
    op.drop_index("ix_processing_jobs_job_status", table_name="processing_jobs")
    op.drop_index("ix_processing_jobs_media_id", table_name="processing_jobs")
    op.drop_table("processing_jobs")
    op.drop_index("ix_detections_track_id", table_name="detections")
    op.drop_index("ix_detections_media_id", table_name="detections")
    op.drop_table("detections")
    op.drop_index("ix_media_files_upload_date", table_name="media_files")
    op.drop_index("ix_media_files_user_id", table_name="media_files")
    op.drop_table("media_files")
    op.drop_table("users")
