"""Final video export service."""
from pathlib import Path

from app.core.config import get_settings
from app.utils.ffmpeg_helper import concat_videos


class ExportService:
    """Combine rendered scene videos into final output."""

    def __init__(self) -> None:
        self.settings = get_settings()

    def export_final_video(self, project_id: str) -> Path:
        root = self.settings.projects_dir / project_id
        scenes_dir = root / "scenes"
        export_dir = root / "exports"
        export_dir.mkdir(parents=True, exist_ok=True)

        scene_videos = sorted(scenes_dir.glob("scene_*.mp4"))
        if not scene_videos:
            raise ValueError("No rendered scene videos found")

        output_file = export_dir / "final_video.mp4"
        concat_videos(scene_videos, output_file)
        return output_file
