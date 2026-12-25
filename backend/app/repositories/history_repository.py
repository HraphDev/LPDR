"""Requêtes de lecture pour historique, recherche et statistiques."""

from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session, selectinload

from backend.app.models import Detection, MediaFile, ProcessingJob


class HistoryRepository:
    """Encapsule les recherches utilisateur et les agrégats d'usage."""

    @staticmethod
    def list_media(
        session: Session,
        user_id: int | None,
        limit: int,
        offset: int,
    ) -> tuple[list[MediaFile], int]:
        """Retourne une page de médias et le total filtré."""

        statement = select(MediaFile).options(
            selectinload(MediaFile.detections),
            selectinload(MediaFile.processing_jobs),
        )
        count_statement = select(func.count(MediaFile.id))
        if user_id is not None:
            statement = statement.where(MediaFile.user_id == user_id)
            count_statement = count_statement.where(MediaFile.user_id == user_id)
        media = list(
            session.scalars(
                statement.order_by(MediaFile.upload_date.desc(), MediaFile.id.desc())
                .limit(limit)
                .offset(offset)
            )
        )
        total = int(session.scalar(count_statement) or 0)
        return media, total

    @staticmethod
    def search_detections(
        session: Session,
        user_id: int | None,
        query: str,
        limit: int,
        offset: int,
    ) -> tuple[list[Detection], int]:
        """Recherche par sous-chaîne parmi les plaques reconnues."""

        escaped = query.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        statement = (
            select(Detection)
            .join(MediaFile, Detection.media_id == MediaFile.id)
            .where(Detection.plate_text.ilike(f"%{escaped}%", escape="\\"))
        )
        count_statement = (
            select(func.count(Detection.id))
            .join(MediaFile, Detection.media_id == MediaFile.id)
            .where(Detection.plate_text.ilike(f"%{escaped}%", escape="\\"))
        )
        if user_id is not None:
            statement = statement.where(MediaFile.user_id == user_id)
            count_statement = count_statement.where(MediaFile.user_id == user_id)
        detections = list(
            session.scalars(
                statement.order_by(Detection.timestamp.desc(), Detection.id.desc())
                .limit(limit)
                .offset(offset)
            )
        )
        total = int(session.scalar(count_statement) or 0)
        return detections, total

    @staticmethod
    def overview(session: Session, user_id: int | None) -> dict[str, int]:
        """Agrège les médias, résultats et statuts du périmètre demandé."""

        media_statement = select(func.count(MediaFile.id))
        detection_statement = select(func.count(Detection.id)).join(
            MediaFile, Detection.media_id == MediaFile.id
        )
        no_plate_statement = (
            select(func.count(MediaFile.id))
            .where(
                ~select(Detection.id).where(Detection.media_id == MediaFile.id).exists(),
                or_(
                    MediaFile.media_type == "image",
                    and_(
                        MediaFile.media_type == "video",
                        select(ProcessingJob.id)
                        .where(
                            ProcessingJob.media_id == MediaFile.id,
                            ProcessingJob.job_status == "completed",
                        )
                        .exists(),
                    ),
                ),
            )
        )
        status_statements = {
            name: select(func.count(Detection.id))
            .join(MediaFile, Detection.media_id == MediaFile.id)
            .where(Detection.status == name)
            for name in ("completed", "low_confidence", "not_recognized")
        }
        if user_id is not None:
            media_statement = media_statement.where(MediaFile.user_id == user_id)
            detection_statement = detection_statement.where(MediaFile.user_id == user_id)
            no_plate_statement = no_plate_statement.where(MediaFile.user_id == user_id)
            status_statements = {
                name: statement.where(MediaFile.user_id == user_id)
                for name, statement in status_statements.items()
            }
        status_counts = {
            name: int(session.scalar(statement) or 0)
            for name, statement in status_statements.items()
        }
        return {
            "total_uploads": int(session.scalar(media_statement) or 0),
            "total_detections": int(session.scalar(detection_statement) or 0),
            "no_plate_uploads": int(session.scalar(no_plate_statement) or 0),
            **status_counts,
        }
