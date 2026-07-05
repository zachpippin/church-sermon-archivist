from __future__ import annotations

from datetime import datetime
from pathlib import Path
from shutil import copy2
from typing import Any

from . import profile as profile_tools
from .audio import cut_audio, detect_cut_window, download_audio, ffprobe_duration
from .cleanup import cleanup_transcript
from .transcribe import text_from_segments, transcribe_with_whisper
from .util import slugify, write_json
from .youtube import choose_latest, discover_channel


def archive_folder(config: dict[str, Any], item_title: str, upload_date: str) -> Path:
    date = upload_date or datetime.now().date().isoformat()
    year = date[:4]
    slug = slugify(item_title)
    return Path(config["paths"]["archive_dir"]) / year / f"{date}-{slug}"


def process_latest(config: dict[str, Any], profile: dict[str, Any]) -> tuple[Path, dict[str, Any], dict[str, Any]]:
    items, stats = discover_channel(config["church"]["youtube_channel_url"])
    item, decision = choose_latest(items, config, profile)
    if item is None:
        raise RuntimeError("No YouTube items found.")

    folder = archive_folder(config, item.title, item.upload_date)
    work_dir = Path(config["paths"]["work_dir"]) / folder.name
    folder.mkdir(parents=True, exist_ok=True)
    work_dir.mkdir(parents=True, exist_ok=True)

    source_audio = download_audio(item.url, work_dir)
    transcript = transcribe_with_whisper(source_audio, work_dir / "whisper", config)
    raw_text = transcript.raw_text
    audio_path = folder / "audio.mp3"
    cut_info: dict[str, Any] | None = None

    if decision == "livestream-needs-cut":
        window = detect_cut_window(transcript.segments, config)
        cut_info = {
            "start": window.start,
            "end": window.end,
            "confidence": window.confidence,
            "reason": window.reason,
        }
        if window.confidence < float(config["cutting"].get("min_confidence", 0.7)):
            raise RuntimeError(
                "Livestream cut was not confident enough. Review the work folder and add "
                "better cutting.start_markers / cutting.end_markers."
            )
        cut_audio(source_audio, audio_path, window)
        raw_text = text_from_segments(transcript.segments, window.start, window.end)
    else:
        copy2(source_audio, audio_path)

    cleanup = cleanup_transcript(raw_text, config, profile)
    profile = profile_tools.learn_terms_from_text(profile, cleanup.text)

    raw_path = folder / "transcript.raw.txt"
    clean_path = folder / "transcript.clean.md"
    notes_path = folder / "cleanup-notes.md"
    raw_path.write_text(raw_text.strip() + "\n", encoding="utf-8")
    clean_path.write_text("# Transcript\n\n" + cleanup.text.strip() + "\n", encoding="utf-8")
    notes_path.write_text("\n".join(f"- {note}" for note in cleanup.notes) + "\n", encoding="utf-8")

    metadata = {
        "title": item.title,
        "youtube_url": item.url,
        "youtube_id": item.video_id,
        "upload_date": item.upload_date,
        "decision": decision,
        "duration_seconds": ffprobe_duration(audio_path),
        "cut": cut_info,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "stats": stats,
    }
    write_json(folder / "metadata.json", metadata)
    return folder, metadata, profile
