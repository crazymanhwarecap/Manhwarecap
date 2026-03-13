"""Project data models."""
from datetime import datetime
from typing import Optional
from uuid import uuid4

from pydantic import BaseModel, Field


class Project(BaseModel):
    """Represents a recap project metadata record."""

    project_id: str = Field(default_factory=lambda: uuid4().hex)
    title: str
    created_at: datetime = Field(default_factory=datetime.utcnow)


class ProjectCreateResponse(BaseModel):
    """API response for project creation."""

    message: str
    project: Project


class ProjectPathInfo(BaseModel):
    """On-disk path references for a project."""

    root: str
    panels_dir: str
    scenes_dir: str
    audio_dir: str
    exports_dir: str
    timeline_file: str
    metadata_file: str


class ProjectStatusResponse(BaseModel):
    """Minimal status response model."""

    project_id: str
    status: str
    detail: Optional[str] = None
