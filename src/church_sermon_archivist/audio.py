from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .util import resolve_executable, run_command


@dataclass
class CutWindow:
    start: float
    end: float | None
    confidence: float
    reason: str


def require_tool(name: str) -> None:
    if resolve_executable(name) is None:
        raise RuntimeError(f"Missing required command: {name}")


def download_audio(url: str, output_dir: Path, filename: str = "source") -> Path:
    require_tool("yt-dlp")
    yt_dlp = resolve_executable("yt-dlp") or "yt-dlp"
    output_dir.mkdir(parents=True, exist_ok=True)
    template = str(output_dir / f"{filename}.%(ext)s")
    run_command(
        [
            yt_dlp,
            "--no-playlist",
            "-x",
            "--audio-format",
            "mp3",
            "--audio-quality",
            "0",
            "-o",
            template,
            url,
        ]
    )
    candidates = sorted(output_dir.glob(f"{filename}.*"))
    mp3s = [path for path in candidates if path.suffix.lower() == ".mp3"]
    if mp3s:
        return mp3s[0]
    if not candidates:
        raise RuntimeError("yt-dlp did not create an audio file.")
    return candidates[0]


def cut_audio(source: Path, target: Path, window: CutWindow) -> Path:
    require_tool("ffmpeg")
    ffmpeg = resolve_executable("ffmpeg") or "ffmpeg"
    target.parent.mkdir(parents=True, exist_ok=True)
    args = [ffmpeg, "-y", "-ss", str(window.start)]
    if window.end is not None:
        args.extend(["-to", str(window.end)])
    args.extend(["-i", str(source), "-vn", "-acodec", "libmp3lame", "-b:a", "128k", str(target)])
    run_command(args)
    return target


def ffprobe_duration(path: Path) -> float | None:
    require_tool("ffprobe")
    ffprobe = resolve_executable("ffprobe") or "ffprobe"
    completed = run_command(
        [
            ffprobe,
            "-v",
            "quiet",
            "-print_format",
            "json",
            "-show_format",
            str(path),
        ]
    )
    data = json.loads(completed.stdout)
    duration = data.get("format", {}).get("duration")
    if duration is None:
        return None
    return float(duration)


def detect_cut_window(segments: list[dict[str, Any]], config: dict[str, Any]) -> CutWindow:
    if not segments:
        return CutWindow(0, None, 0.0, "No transcript segments available.")

    cutting = config["cutting"]
    min_start = float(cutting.get("min_minutes_before_sermon", 10)) * 60
    start_markers = [marker.casefold() for marker in cutting.get("start_markers", [])]
    end_markers = [marker.casefold() for marker in cutting.get("end_markers", [])]

    start = 0.0
    confidence = 0.35
    reason = "No start marker found; using beginning of audio."
    for segment in segments:
        text = str(segment.get("text", "")).casefold()
        segment_start = float(segment.get("start", 0.0))
        if segment_start < min_start:
            continue
        if any(marker in text for marker in start_markers):
            start = max(0.0, segment_start - 8.0)
            confidence = 0.75
            reason = f"Start marker found near {segment_start:.1f}s."
            break

    end: float | None = None
    for segment in reversed(segments):
        text = str(segment.get("text", "")).casefold()
        segment_end = float(segment.get("end", segment.get("start", 0.0)))
        if segment_end <= start + 120:
            continue
        if any(marker in text for marker in end_markers):
            end = segment_end + 12.0
            confidence = min(0.9, confidence + 0.1)
            reason += f" End marker found near {segment_end:.1f}s."
            break

    return CutWindow(start=start, end=end, confidence=confidence, reason=reason)
