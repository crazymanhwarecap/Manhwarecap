"""Chapter ingestion and panel extraction service."""
from pathlib import Path

from fastapi import UploadFile

from app.models.project import Project
from app.utils.file_manager import (
    ensure_project_dirs,
    extract_images_from_zip,
    save_json,
    validate_zip_file,
)


class ChapterProcessorService:
    """Create project and extract chapter panel images."""

    async def create_project_from_upload(self, title: str, upload: UploadFile) -> tuple[Project, list[str]]:
        project = Project(title=title)
        paths = ensure_project_dirs(project)

        temp_zip_path = Path(paths.root) / upload.filename
        temp_zip_path.write_bytes(await upload.read())
        validate_zip_file(temp_zip_path)

        panels = extract_images_from_zip(temp_zip_path, Path(paths.panels_dir))
        if not panels:
            raise ValueError("No valid image files found in archive")

        save_json(Path(paths.metadata_file), project.model_dump(mode="json"))
        temp_zip_path.unlink(missing_ok=True)
        return project, panels
