"""Scene rendering service using MoviePy."""
from pathlib import Path

import cv2
from moviepy import AudioFileClip, CompositeVideoClip, ImageClip, concatenate_videoclips

from app.core.config import get_settings
from app.models.scene import Scene
from app.utils.logger import get_logger

logger = get_logger(__name__)


class VideoRendererService:
    """Render individual scene videos with transitions and zoom effects."""

    def __init__(self) -> None:
        self.settings = get_settings()

    def render_scene(self, project_id: str, scene: Scene) -> Path:
        root = self.settings.projects_dir / project_id
        panels_dir = root / "panels"
        audio_path = root / "audio" / f"scene_{scene.scene_id}.mp3"
        scenes_dir = root / "scenes"
        output_path = scenes_dir / f"scene_{scene.scene_id}.mp4"
        scenes_dir.mkdir(parents=True, exist_ok=True)

        if not audio_path.exists():
            raise FileNotFoundError(f"Missing narration audio: {audio_path.name}")

        audio_clip = AudioFileClip(str(audio_path))
        panel_duration = audio_clip.duration / max(1, len(scene.panels))
        clips = []

        for panel in scene.panels:
            panel_path = panels_dir / panel.image
            if not panel_path.exists():
                logger.error("Missing panel image %s", panel.image)
                continue

            clip = self._make_ken_burns_clip(panel_path, panel_duration)
            clip = clip.crossfadein(0.3).crossfadeout(0.3)
            clips.append(clip)

        if not clips:
            raise ValueError("No valid panel clips to render")

        video = concatenate_videoclips(clips, method="compose", padding=-0.2)
        composite = CompositeVideoClip([video]).with_audio(audio_clip)
        composite.write_videofile(
            str(output_path),
            fps=self.settings.video_fps,
            codec="libx264",
            audio_codec="aac",
            threads=4,
            logger=None,
        )

        for clip in clips:
            clip.close()
        audio_clip.close()
        composite.close()

        logger.info("Rendered scene video: %s", output_path)
        return output_path

    def _make_ken_burns_clip(self, image_path: Path, duration: float) -> ImageClip:
        """Create subtle zoom effect while fitting 1080p canvas."""
        frame = cv2.imread(str(image_path))
        if frame is None:
            raise ValueError(f"Unable to read image: {image_path}")

        h, w, _ = frame.shape
        target_w, target_h = self.settings.video_width, self.settings.video_height
        scale = max(target_w / w, target_h / h)

        clip = ImageClip(str(image_path)).resized(scale).with_duration(duration)
        clip = clip.with_position("center")
        clip = clip.resized(lambda t: 1 + 0.05 * (t / max(duration, 0.01)))
        return clip
