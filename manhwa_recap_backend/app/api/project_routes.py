"""Project-related API routes."""
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.models.project import ProjectCreateResponse
from app.services.chapter_processor import ChapterProcessorService
from app.services.scene_generator import SceneGeneratorService
from app.utils.logger import get_logger
from app.utils.timeline_manager import load_timeline
from app.core.config import get_settings

router = APIRouter(tags=["projects"])
logger = get_logger(__name__)
settings = get_settings()

chapter_processor = ChapterProcessorService()
scene_generator = SceneGeneratorService()


@router.post("/create_project", response_model=ProjectCreateResponse)
async def create_project(title: str = Form(...), chapter_zip: UploadFile = File(...)):
    """Create a new project and extract chapter panels from uploaded ZIP."""
    try:
        project, panels = await chapter_processor.create_project_from_upload(title, chapter_zip)
        return ProjectCreateResponse(message=f"Project created with {len(panels)} panels", project=project)
    except Exception as exc:  # FastAPI-level boundary for consistent API errors
        logger.exception("create_project failed")
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/generate_scenes/{project_id}")
def generate_scenes(project_id: str):
    """Generate and save scene breakdown using OpenAI."""
    try:
        timeline = scene_generator.generate_scenes(project_id)
        return {"project_id": project_id, "scene_count": len(timeline.scenes), "timeline": timeline.model_dump()}
    except Exception as exc:
        logger.exception("generate_scenes failed")
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/projects/{project_id}/timeline")
def get_timeline(project_id: str):
    """Retrieve timeline.json for a project."""
    timeline_file = settings.projects_dir / project_id / "timeline.json"
    if not timeline_file.exists():
        raise HTTPException(status_code=404, detail="Timeline not found")
    timeline = load_timeline(Path(timeline_file))
    return timeline.model_dump()
