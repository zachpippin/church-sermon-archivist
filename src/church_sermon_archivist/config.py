from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any

import yaml


CONFIG_FILE = "church-sermon-archivist.yml"
PROFILE_FILE = "church_profile.yml"


DEFAULT_CONFIG: dict[str, Any] = {
    "church": {
        "name": "",
        "website_url": "",
        "youtube_channel_url": "",
        "timezone": "America/New_York",
    },
    "schedule": {
        "weekday": "Sunday",
        "hour": 13,
        "minute": 30,
    },
    "paths": {
        "archive_dir": "archive",
        "work_dir": "work",
        "reports_dir": "reports",
        "profile_path": PROFILE_FILE,
    },
    "youtube": {
        "lookback_days": 8,
        "prefer_sermon_only": True,
        "sermon_keywords": ["sermon", "message", "teaching"],
        "livestream_keywords": ["live", "livestream", "worship service", "service"],
        "non_sermon_keywords": ["short", "announcement", "promo"],
    },
    "audio": {
        "format": "mp3",
        "bitrate": "128k",
    },
    "transcription": {
        "engine": "local-whisper",
        "whisper_command": "whisper",
        "model": "base",
        "language": "en",
    },
    "cleanup": {
        "mode": "local-rules",
        "external_command": "",
        "paragraph_sentences": 5,
        "preferred_bible_translation": "",
    },
    "cutting": {
        "enabled": True,
        "min_confidence": 0.7,
        "min_minutes_before_sermon": 10,
        "start_markers": [
            "open your bibles",
            "turn with me",
            "we are going to be in",
            "we're going to be in",
            "this morning we are",
            "good morning church",
            "my name is",
        ],
        "end_markers": [
            "let's pray",
            "let us pray",
            "bow your heads",
            "in jesus name",
            "amen",
        ],
    },
}


DEFAULT_PROFILE: dict[str, Any] = {
    "church_name": "",
    "website_url": "",
    "youtube_channel_url": "",
    "known_speakers": [],
    "preferred_terms": {
        "sermon": "sermon",
        "small_groups": "",
        "church_family": "church family",
    },
    "glossary": [],
    "learned_terms": [],
    "intro_patterns": [],
    "outro_patterns": [],
    "style_notes": [
        "Preserve spoken-word tone.",
        "Prefer readable paragraphs over verbatim caption line breaks.",
        "Do not rewrite the sermon into essay prose.",
    ],
    "archive_observations": {
        "last_planned_at": "",
        "known_video_count": 0,
        "known_stream_count": 0,
        "deduped_count": 0,
    },
}


def deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    result = deepcopy(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = deep_merge(result[key], value)
        else:
            result[key] = value
    return result


def load_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if data is None:
        return {}
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a YAML mapping.")
    return data


def save_yaml(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        yaml.safe_dump(data, sort_keys=False, allow_unicode=False),
        encoding="utf-8",
    )


def load_config(path: Path | str = CONFIG_FILE) -> dict[str, Any]:
    config_path = Path(path)
    return deep_merge(DEFAULT_CONFIG, load_yaml(config_path))


def save_config(config: dict[str, Any], path: Path | str = CONFIG_FILE) -> None:
    save_yaml(Path(path), config)


def load_profile(config: dict[str, Any]) -> dict[str, Any]:
    profile_path = Path(config["paths"]["profile_path"])
    return deep_merge(DEFAULT_PROFILE, load_yaml(profile_path))


def save_profile(config: dict[str, Any], profile: dict[str, Any]) -> None:
    save_yaml(Path(config["paths"]["profile_path"]), profile)


def ensure_dirs(config: dict[str, Any]) -> None:
    for key in ("archive_dir", "work_dir", "reports_dir"):
        Path(config["paths"][key]).mkdir(parents=True, exist_ok=True)
