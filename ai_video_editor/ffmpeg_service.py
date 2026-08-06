"""FFmpeg-backed video operations."""

from __future__ import annotations

import os
from pathlib import Path
import shutil
import subprocess
import tempfile


class VideoProcessingError(RuntimeError):
    """Raised when a video cannot be processed."""


def validate_input(video_path: Path, duration: float) -> None:
    """Validate values before starting an FFmpeg process."""
    if video_path.suffix.lower() != ".mp4":
        raise ValueError("Please choose an MP4 video.")
    if not video_path.is_file():
        raise ValueError("The selected video no longer exists.")
    if video_path.name.lower() == "output.mp4":
        raise ValueError("Please rename output.mp4 before using it as the input.")
    if duration <= 0:
        raise ValueError("Target duration must be greater than zero.")


def trim_video(video_path: Path, duration: float) -> Path:
    """Trim *video_path* from its beginning and atomically save output.mp4."""
    video_path = video_path.resolve()
    validate_input(video_path, duration)

    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        raise VideoProcessingError(
            "FFmpeg was not found. Install it and add its bin folder to PATH."
        )

    output_path = video_path.with_name("output.mp4")
    file_descriptor, temporary_name = tempfile.mkstemp(
        prefix="ai-video-editor-", suffix=".mp4", dir=video_path.parent
    )
    os.close(file_descriptor)
    temporary_path = Path(temporary_name)

    command = [
        ffmpeg,
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-i",
        str(video_path),
        "-t",
        f"{duration:g}",
        "-map",
        "0:v:0",
        "-map",
        "0:a?",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-c:a",
        "aac",
        "-movflags",
        "+faststart",
        str(temporary_path),
    ]

    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=False,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        if completed.returncode != 0:
            details = completed.stderr.strip() or "FFmpeg returned an unknown error."
            raise VideoProcessingError(f"Could not trim the video:\n{details}")
        temporary_path.replace(output_path)
    finally:
        temporary_path.unlink(missing_ok=True)

    return output_path
