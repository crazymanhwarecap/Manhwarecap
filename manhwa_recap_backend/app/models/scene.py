"""Scene and panel data models."""
from typing import List, Optional

from pydantic import BaseModel, Field


class Panel(BaseModel):
    """A single panel placement in a scene timeline."""

    image: str
    start_time: float = Field(ge=0)
    end_time: float = Field(gt=0)


class Scene(BaseModel):
    """A recap scene generated from chapter panels."""

    scene_id: int
    title: str
    narration: str
    audio_file: Optional[str] = None
    duration: Optional[float] = None
    panels: List[Panel] = Field(default_factory=list)


class SceneUpdateRequest(BaseModel):
    """Editable fields for scene updates."""

    title: Optional[str] = None
    narration: Optional[str] = None
    panels: Optional[List[Panel]] = None
