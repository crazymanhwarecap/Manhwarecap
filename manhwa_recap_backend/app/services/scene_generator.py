"""Scene generation powered by OpenAI."""
import json
from pathlib import Path

from openai import OpenAI

from app.core.config import get_settings
from app.models.scene import Panel, Scene
from app.models.timeline import Timeline
from app.utils.file_manager import list_panels
from app.utils.logger import get_logger
from app.utils.timeline_manager import save_timeline

logger = get_logger(__name__)

PROMPT_TEMPLATE = """Break this manhwa chapter into 8–12 dramatic recap scenes.

For each scene include:
- title
- narration (80–120 words)
- panel references

Return strict JSON array format like:
[
  {"title":"...","narration":"...","panels":["panel1.jpg","panel2.jpg"]}
]

Panels available:
{panels}
"""


class SceneGeneratorService:
    """Generate scene timeline using LLM or fallback logic."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self.client = OpenAI(api_key=self.settings.openai_api_key) if self.settings.openai_api_key else None

    def generate_scenes(self, project_id: str) -> Timeline:
        root = self.settings.projects_dir / project_id
        panels_dir = root / "panels"
        timeline_file = root / "timeline.json"

        panels = list(list_panels(panels_dir))
        if not panels:
            raise ValueError("No panels found for project")

        scene_specs = self._generate_with_openai(panels) if self.client else self._fallback_scene_specs(panels)
        scenes: list[Scene] = []
        for idx, spec in enumerate(scene_specs, start=1):
            panel_refs = [p for p in spec.get("panels", []) if p in panels] or panels[max(0, idx - 1): idx + 1]
            scene_panels = self._build_panels(panel_refs)
            scenes.append(
                Scene(
                    scene_id=idx,
                    title=spec.get("title", f"Scene {idx}"),
                    narration=spec.get("narration", "Narration pending."),
                    panels=scene_panels,
                )
            )

        timeline = Timeline(scenes=scenes)
        save_timeline(timeline_file, timeline)
        return timeline

    def _generate_with_openai(self, panels: list[str]) -> list[dict]:
        prompt = PROMPT_TEMPLATE.format(panels=", ".join(panels))
        logger.info("Generating scenes with OpenAI model=%s", self.settings.openai_model)
        response = self.client.responses.create(
            model=self.settings.openai_model,
            input=prompt,
            max_output_tokens=1800,
        )
        text = response.output_text
        return json.loads(text)

    def _fallback_scene_specs(self, panels: list[str]) -> list[dict]:
        """Fallback deterministic split when OpenAI key is not configured."""
        chunk_size = max(1, len(panels) // 8)
        chunks = [panels[i:i + chunk_size] for i in range(0, len(panels), chunk_size)][:12]
        return [
            {
                "title": f"Recap Beat {i + 1}",
                "narration": "This sequence advances the conflict while revealing key character motivations.",
                "panels": chunk,
            }
            for i, chunk in enumerate(chunks)
        ]

    @staticmethod
    def _build_panels(panel_refs: list[str]) -> list[Panel]:
        duration_per_panel = 5.0
        timeline_panels = []
        cursor = 0.0
        for image_name in panel_refs:
            timeline_panels.append(Panel(image=image_name, start_time=cursor, end_time=cursor + duration_per_panel))
            cursor += duration_per_panel
        return timeline_panels
