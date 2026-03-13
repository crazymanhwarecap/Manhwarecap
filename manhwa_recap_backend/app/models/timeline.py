"""Timeline data model."""
from typing import List

from pydantic import BaseModel, Field

from app.models.scene import Scene


class Timeline(BaseModel):
    """Collection of scenes in playback order."""

    scenes: List[Scene] = Field(default_factory=list)
