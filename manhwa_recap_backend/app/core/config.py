"""Application configuration management."""
from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Environment-driven settings for the application."""

    app_name: str = "Manhwa Recap Studio"
    app_env: str = "development"
    base_dir: Path = Path(__file__).resolve().parents[2]
    projects_dir: Path = Field(default_factory=lambda: Path(__file__).resolve().parents[2] / "projects")

    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    elevenlabs_api_key: str = ""
    elevenlabs_voice_id: str = "EXAVITQu4vr4xnSDxMaL"

    video_width: int = 1920
    video_height: int = 1080
    video_fps: int = 24

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    """Return a cached settings object."""
    settings = Settings()
    settings.projects_dir.mkdir(parents=True, exist_ok=True)
    return settings
