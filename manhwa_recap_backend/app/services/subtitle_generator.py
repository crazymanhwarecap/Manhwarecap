"""Subtitle generation utility."""
from pathlib import Path


def create_srt(narration: str, duration_seconds: float, output_file: Path) -> Path:
    """Create minimal single-block subtitle file."""
    output_file.parent.mkdir(parents=True, exist_ok=True)
    end_ts = _format_ts(duration_seconds)
    content = f"1\n00:00:00,000 --> {end_ts}\n{narration.strip()}\n"
    output_file.write_text(content, encoding="utf-8")
    return output_file


def _format_ts(seconds: float) -> str:
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds - int(seconds)) * 1000)
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"
