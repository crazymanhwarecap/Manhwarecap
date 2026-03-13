"""Rendering and export endpoints."""
from fastapi import APIRouter, BackgroundTasks, HTTPException

from app.services.export_service import ExportService
from app.utils.logger import get_logger

router = APIRouter(tags=["render"])
logger = get_logger(__name__)
export_service = ExportService()


@router.post("/export_video/{project_id}")
def export_video(project_id: str, background_tasks: BackgroundTasks):
    """Combine rendered scenes into final YouTube-ready video."""

    def _export_task() -> None:
        try:
            export_service.export_final_video(project_id)
            logger.info("Final export complete for %s", project_id)
        except Exception:
            logger.exception("export_video failed for %s", project_id)

    background_tasks.add_task(_export_task)
    return {"message": "Final export started", "project_id": project_id}


@router.get("/export_video/{project_id}")
def export_video_sync(project_id: str):
    """Synchronous export endpoint for environments without job queue."""
    try:
        output = export_service.export_final_video(project_id)
        return {"message": "Final export complete", "output": str(output)}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
