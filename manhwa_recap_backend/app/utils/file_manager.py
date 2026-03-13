"""Filesystem helpers for project assets."""
import json
import zipfile
from pathlib import Path
from typing import Iterable, List

from app.core.config import get_settings
from app.models.project import Project, ProjectPathInfo
from app.utils.logger import get_logger

logger = get_logger(__name__)

ALLOWED_IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp"}


def ensure_project_dirs(project: Project) -> ProjectPathInfo:
    """Create and return all directories for a project."""
    settings = get_settings()
    root = settings.projects_dir / project.project_id
    panels_dir = root / "panels"
    scenes_dir = root / "scenes"
    audio_dir = root / "audio"
    exports_dir = root / "exports"

    for path in [root, panels_dir, scenes_dir, audio_dir, exports_dir]:
        path.mkdir(parents=True, exist_ok=True)

    info = ProjectPathInfo(
        root=str(root),
        panels_dir=str(panels_dir),
        scenes_dir=str(scenes_dir),
        audio_dir=str(audio_dir),
        exports_dir=str(exports_dir),
        timeline_file=str(root / "timeline.json"),
        metadata_file=str(root / "project.json"),
    )
    return info


def save_json(path: Path, data: dict | list) -> None:
    """Write JSON file with UTF-8 and pretty formatting."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def load_json(path: Path) -> dict | list:
    """Load JSON and raise if missing."""
    return json.loads(path.read_text(encoding="utf-8"))


def validate_zip_file(zip_path: Path) -> None:
    """Ensure zip file is valid before extraction."""
    if zip_path.suffix.lower() != ".zip":
        raise ValueError("Uploaded file must be a .zip archive")
    if not zipfile.is_zipfile(zip_path):
        raise ValueError("Invalid ZIP file")


def extract_images_from_zip(zip_path: Path, output_dir: Path) -> List[str]:
    """Extract only supported image files and return sorted names."""
    output_dir.mkdir(parents=True, exist_ok=True)
    extracted: list[str] = []
    with zipfile.ZipFile(zip_path, "r") as zip_ref:
        for member in zip_ref.namelist():
            member_path = Path(member)
            if member_path.suffix.lower() not in ALLOWED_IMAGE_SUFFIXES:
                continue
            target_name = member_path.name
            target_path = output_dir / target_name
            with zip_ref.open(member) as source, target_path.open("wb") as target:
                target.write(source.read())
            extracted.append(target_name)

    extracted.sort()
    logger.info("Extracted %s image(s) from chapter archive", len(extracted))
    return extracted


def list_panels(panels_dir: Path) -> Iterable[str]:
    """List panels in deterministic order."""
    return [p.name for p in sorted(panels_dir.iterdir()) if p.suffix.lower() in ALLOWED_IMAGE_SUFFIXES]
