"""Timeline persistence helpers."""
from pathlib import Path

from app.models.scene import Scene
from app.models.timeline import Timeline
from app.utils.file_manager import load_json, save_json


def save_timeline(timeline_path: Path, timeline: Timeline) -> None:
    """Persist timeline in requested list-based JSON format."""
    payload = [scene.model_dump() for scene in timeline.scenes]
    for scene in payload:
        for panel in scene.get("panels", []):
            panel["start"] = panel.pop("start_time")
            panel["end"] = panel.pop("end_time")
    save_json(timeline_path, payload)


def load_timeline(timeline_path: Path) -> Timeline:
    """Load timeline file into model."""
    raw = load_json(timeline_path)
    scenes = []
    for scene_data in raw:
        for panel in scene_data.get("panels", []):
            panel["start_time"] = panel.pop("start")
            panel["end_time"] = panel.pop("end")
        scenes.append(Scene(**scene_data))
    return Timeline(scenes=scenes)
