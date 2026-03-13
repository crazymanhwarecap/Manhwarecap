"""ElevenLabs voice generation service."""
from pathlib import Path

import requests

from app.core.config import get_settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


class VoiceGeneratorService:
    """Generate narration audio with ElevenLabs API."""

    def __init__(self) -> None:
        self.settings = get_settings()

    def generate_voice(self, text: str, output_file: Path) -> Path:
        """Synthesize speech into an MP3 file."""
        if not self.settings.elevenlabs_api_key:
            raise ValueError("ELEVENLABS_API_KEY is not configured")

        url = f"https://api.elevenlabs.io/v1/text-to-speech/{self.settings.elevenlabs_voice_id}"
        headers = {
            "xi-api-key": self.settings.elevenlabs_api_key,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
        }
        payload = {
            "text": text,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": {"stability": 0.4, "similarity_boost": 0.8},
        }

        response = requests.post(url, json=payload, headers=headers, timeout=90)
        response.raise_for_status()

        output_file.parent.mkdir(parents=True, exist_ok=True)
        output_file.write_bytes(response.content)
        logger.info("Generated voice file: %s", output_file)
        return output_file
