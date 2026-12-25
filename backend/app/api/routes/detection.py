"""Endpoints de traitement et de consultation des images."""

from typing import Annotated, Any

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    Request,
    Response,
    UploadFile,
    status,
)
from sqlalchemy.orm import Session

from backend.app.api.dependencies import (
    get_current_user,
    get_db,
    get_file_manager,
    get_pipeline,
    get_video_task,
)
from backend.app.api.file_validation import (
    decode_image,
    read_upload_bytes,
    validate_video,
)
from backend.app.models import User
from backend.app.repositories.media_repository import MediaRepository
from backend.app.schemas.detection import ImageDetectionResponse, PlateDetectionResponse
from backend.app.schemas.video import VideoJobResponse
from backend.app.services.detection_service import DetectionService, response_status
from backend.app.services.video_submission_service import (
    QueueUnavailableError,
    VideoSubmissionService,
)
from src.core.types import PlateResult

router = APIRouter(prefix="/detection", tags=["détection"])


@router.post("/image", response_model=ImageDetectionResponse)
async def detect_image(
    request: Request,
    upload: Annotated[UploadFile, File(...)],
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_db)],
    pipeline: Annotated[Any, Depends(get_pipeline)],
    file_manager: Annotated[Any, Depends(get_file_manager)],
) -> ImageDetectionResponse:
    """Valide, analyse et persiste une image envoyée par un compte authentifié."""

    config = request.app.state.backend_config.uploads
    content = await read_upload_bytes(upload, config, "image")
    image = decode_image(content)
    service = DetectionService(pipeline, file_manager)
    media, results, processing_time_ms = service.process_image(
        session=session,
        user=user,
        filename=upload.filename or "upload",
        content_type=(upload.content_type or "").split(";", maxsplit=1)[0].strip().lower(),
        content=content,
        image=image,
    )
    return _image_response(media.id, results, processing_time_ms)


@router.post(
    "/video",
    response_model=VideoJobResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def submit_video(
    request: Request,
    upload: Annotated[UploadFile, File(...)],
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_db)],
    file_manager: Annotated[Any, Depends(get_file_manager)],
    video_task: Annotated[Any, Depends(get_video_task)],
) -> VideoJobResponse:
    """Valide une vidéo puis place son traitement dans Celery."""

    content_type = (upload.content_type or "").split(";", maxsplit=1)[0].strip().lower()
    content = await read_upload_bytes(
        upload,
        request.app.state.backend_config.uploads,
        "video",
    )
    video_limits = request.app.state.backend_config.video
    validate_video(
        content,
        content_type,
        max_duration_seconds=video_limits.max_duration_seconds,
        max_frames=video_limits.max_frames,
    )
    try:
        media, job = VideoSubmissionService(file_manager, video_task).submit(
            session=session,
            user=user,
            filename=upload.filename or "upload",
            content_type=content_type,
            content=content,
        )
    except QueueUnavailableError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    return VideoJobResponse(
        detection_id=media.id,
        job_id=job.id,
        job_status=job.job_status,
        detections=[],
        processing_time_ms=None,
    )


@router.get("/{detection_id}/original", response_class=Response)
def read_original_media(
    detection_id: int,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_db)],
    file_manager: Annotated[Any, Depends(get_file_manager)],
) -> Response:
    """Renvoie le fichier d'origine d'une analyse au propriétaire ou à un admin."""

    media = _owned_media(session, user, detection_id)
    content = _download_or_404(file_manager, media.object_key)
    return Response(
        content=content,
        media_type=media.content_type,
        headers={"Cache-Control": "private, no-store"},
    )


@router.get("/{detection_id}/crops/{plate_id}", response_class=Response)
def read_plate_crop(
    detection_id: int,
    plate_id: int,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_db)],
    file_manager: Annotated[Any, Depends(get_file_manager)],
) -> Response:
    """Renvoie le crop JPEG d'une plaque appartenant à l'analyse demandée."""

    media = _owned_media(session, user, detection_id)
    plate = next((item for item in media.detections if item.id == plate_id), None)
    if plate is None or not plate.crop_object_key:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Crop introuvable.")
    content = _download_or_404(file_manager, plate.crop_object_key)
    return Response(
        content=content,
        media_type="image/jpeg",
        headers={"Cache-Control": "private, no-store"},
    )


def _owned_media(session: Session, user: User, media_id: int):
    """Charge un média dans le périmètre du compte, sinon 404."""

    owner_id = None if user.role == "admin" else user.id
    media = MediaRepository.get_for_user(session, media_id, owner_id)
    if media is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analyse introuvable.")
    return media


def _download_or_404(file_manager: Any, object_key: str) -> bytes:
    """Lit un objet; un objet absent du stockage devient 404, le reste remonte."""

    try:
        return file_manager.download_bytes(object_key)
    except Exception as exc:
        if getattr(exc, "code", None) in {"NoSuchKey", "NoSuchObject"} or isinstance(
            exc, KeyError
        ):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Fichier absent du stockage.",
            ) from exc
        raise


@router.get(
    "/{detection_id}",
    response_model=ImageDetectionResponse | VideoJobResponse,
)
def get_detection(
    detection_id: int,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_db)],
) -> ImageDetectionResponse | VideoJobResponse:
    """Récupère une analyse par l'identifiant de son média."""

    owner_id = None if user.role == "admin" else user.id
    media = MediaRepository.get_for_user(session, detection_id, owner_id)
    if media is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analyse introuvable.")
    if media.media_type == "video":
        job = media.processing_jobs[-1] if media.processing_jobs else None
        if job is None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Le job vidéo associé est introuvable.",
            )
        return VideoJobResponse(
            detection_id=media.id,
            job_id=job.id,
            job_status=job.job_status,
            detections=[
                PlateDetectionResponse(
                    text=item.plate_text,
                    confidence=item.confidence,
                    bounding_box=(
                        int(item.bbox["x1"]),
                        int(item.bbox["y1"]),
                        int(item.bbox["x2"]),
                        int(item.bbox["y2"]),
                    ),
                    status=item.status,
                )
                for item in media.detections
            ],
            processing_time_ms=media.processing_time_ms,
        )
    results = [
        PlateResult(
            bbox=(
                int(detection.bbox["x1"]),
                int(detection.bbox["y1"]),
                int(detection.bbox["x2"]),
                int(detection.bbox["y2"]),
            ),
            plate_text=detection.plate_text,
            confidence=detection.confidence,
            status=detection.status,
        )
        for detection in media.detections
    ]
    return _image_response(media.id, results, media.processing_time_ms or 0)


def _image_response(
    media_id: int,
    results: list[PlateResult],
    processing_time_ms: int,
) -> ImageDetectionResponse:
    """Formate la réponse selon le contrat du README."""

    plates = [
        PlateDetectionResponse(
            text=result.plate_text,
            confidence=result.confidence,
            bounding_box=result.bbox,
            status=result.status,
        )
        for result in results
    ]
    return ImageDetectionResponse(
        status=response_status(results),
        detection_id=media_id,
        detected=bool(plates),
        plate=plates[0] if plates else None,
        plates=plates,
        processing_time_ms=processing_time_ms,
    )
