from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .util import resolve_executable, run_command


@dataclass
class TranscriptResult:
    raw_text: str
    raw_text_path: Path
    json_path: Path | None
    segments: list[dict[str, Any]]


def transcribe_with_whisper(audio_path: Path, output_dir: Path, config: dict[str, Any]) -> TranscriptResult:
    transcription = config["transcription"]
    command = transcription.get("whisper_command", "whisper")
    resolved_command = resolve_executable(command)
    if resolved_command is None:
        raise RuntimeError(
            f"Local Whisper command '{command}' was not found. Install local Whisper or set "
            "transcription.whisper_command in church-sermon-archivist.yml."
        )

    output_dir.mkdir(parents=True, exist_ok=True)
    args = [
        resolved_command,
        str(audio_path),
        "--model",
        str(transcription.get("model", "base")),
        "--language",
        str(transcription.get("language", "en")),
        "--task",
        "transcribe",
        "--output_dir",
        str(output_dir),
        "--output_format",
        "all",
    ]
    run_command(args)

    stem = audio_path.stem
    txt_path = output_dir / f"{stem}.txt"
    if not txt_path.exists():
        txt_candidates = sorted(output_dir.glob("*.txt"))
        if not txt_candidates:
            raise RuntimeError("Whisper did not produce a .txt transcript.")
        txt_path = txt_candidates[0]

    json_path = output_dir / f"{stem}.json"
    segments: list[dict[str, Any]] = []
    if json_path.exists():
        data = json.loads(json_path.read_text(encoding="utf-8"))
        raw_segments = data.get("segments", [])
        if isinstance(raw_segments, list):
            segments = [segment for segment in raw_segments if isinstance(segment, dict)]

    return TranscriptResult(
        raw_text=txt_path.read_text(encoding="utf-8"),
        raw_text_path=txt_path,
        json_path=json_path if json_path.exists() else None,
        segments=segments,
    )


def text_from_segments(segments: list[dict[str, Any]], start: float, end: float | None) -> str:
    selected: list[str] = []
    for segment in segments:
        segment_start = float(segment.get("start", 0.0))
        segment_end = float(segment.get("end", segment_start))
        if segment_end < start:
            continue
        if end is not None and segment_start > end:
            continue
        text = str(segment.get("text", "")).strip()
        if text:
            selected.append(text)
    return " ".join(selected)
