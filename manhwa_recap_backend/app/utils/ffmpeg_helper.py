"""FFmpeg helper wrappers."""
from pathlib import Path

import ffmpeg


def concat_videos(video_files: list[Path], output_file: Path) -> None:
    """Concatenate videos using ffmpeg concat demuxer."""
    list_file = output_file.parent / "concat_list.txt"
    list_file.write_text("\n".join([f"file '{v.resolve()}'" for v in video_files]), encoding="utf-8")

    (
        ffmpeg
        .input(str(list_file), format="concat", safe=0)
        .output(str(output_file), c="copy")
        .overwrite_output()
        .run(quiet=True)
    )
