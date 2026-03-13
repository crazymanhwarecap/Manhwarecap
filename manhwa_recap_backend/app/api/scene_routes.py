"""Scene editing and narration endpoints."""
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, HTTPException

from app.core.config import get_settings
from app.models.scene import SceneUpdateRequest
from app.services.video_renderer import VideoRendererService
from app.services.voice_generator import VoiceGeneratorService
from app.utils.logger import get_logger
from app.utils.timeline_manager import load_timeline, save_timeline

router = APIRouter(tags=["scenes"])
logger = get_logger(__name__)
settings = get_settings()
voice_service = VoiceGeneratorService()
renderer = VideoRendererService()


@router.put("/update_scene/{project_id}/{scene_id}")
def update_scene(project_id: str, scene_id: int, payload: SceneUpdateRequest):
    """Update scene title, narration, and panel mapping."""
    timeline_file = settings.projects_dir / project_id / "timeline.json"
    if not timeline_file.exists():
        raise HTTPException(status_code=404, detail="Timeline not found")

    timeline = load_timeline(Path(timeline_file))
    scene = next((s for s in timeline.scenes if s.scene_id == scene_id), None)
    if not scene:
        raise HTTPException(status_code=404, detail="Scene not found")

    if payload.title is not None:
        scene.title = payload.title
    if payload.narration is not None:
        scene.narration = payload.narration
    if payload.panels is not None:
        scene.panels = payload.panels

    save_timeline(Path(timeline_file), timeline)
    return {"message": "Scene updated", "scene": scene.model_dump()}


@router.post("/generate_voice/{project_id}/{scene_id}")
def generate_voice(project_id: str, scene_id: int):
    """Generate voice-over audio file for a scene narration."""
    timeline_file = settings.projects_dir / project_id / "timeline.json"
    if not timeline_file.exists():
        raise HTTPException(status_code=404, detail="Timeline not found")

    timeline = load_timeline(Path(timeline_file))
    scene = next((s for s in timeline.scenes if s.scene_id == scene_id), None)
    if not scene:
        raise HTTPException(status_code=404, detail="Scene not found")

    try:
        output_file = settings.projects_dir / project_id / "audio" / f"scene_{scene_id}.mp3"
        voice_service.generate_voice(scene.narration, output_file)
        scene.audio_file = output_file.name
        save_timeline(Path(timeline_file), timeline)
        return {"message": "Voice generated", "audio_file": scene.audio_file}
    except Exception as exc:
        logger.exception("generate_voice failed")
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/render_scene/{project_id}/{scene_id}")
def render_scene(project_id: str, scene_id: int, background_tasks: BackgroundTasks):
    """Render a scene asynchronously as an MP4 file."""
    timeline_file = settings.projects_dir / project_id / "timeline.json"
    if not timeline_file.exists():
        raise HTTPException(status_code=404, detail="Timeline not found")

    timeline = load_timeline(Path(timeline_file))
    scene = next((s for s in timeline.scenes if s.scene_id == scene_id), None)
    if not scene:
        raise HTTPException(status_code=404, detail="Scene not found")

    def _render_task() -> None:
        renderer.render_scene(project_id, scene)

    background_tasks.add_task(_render_task)
    return {"message": "Scene render started", "scene_id": scene_id}
