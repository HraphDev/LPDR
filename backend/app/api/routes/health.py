"""Route de disponibilité de l'API."""

from fastapi import APIRouter, Request

router = APIRouter(tags=["santé"])


@router.get("/health")
def health(request: Request) -> dict[str, str]:
    """Expose l'état de l'API et les composants optionnels configurés."""

    pipeline_state = "loaded" if request.app.state.pipeline is not None else "unavailable"
    storage_state = "configured" if request.app.state.file_manager is not None else "unavailable"
    queue_state = "configured" if request.app.state.video_task is not None else "unavailable"
    return {
        "status": "ok",
        "pipeline": pipeline_state,
        "storage": storage_state,
        "video_queue": queue_state,
    }
