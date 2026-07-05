from __future__ import annotations

import re
from collections import Counter
from datetime import datetime, timezone
from typing import Any, Iterable


TITLE_WORD_RE = re.compile(r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,3}\b")


def normalize_term(term: str) -> str:
    return re.sub(r"\s+", " ", term.strip())


def merge_unique(existing: Iterable[str], new_values: Iterable[str], limit: int = 100) -> list[str]:
    seen: set[str] = set()
    output: list[str] = []
    for value in [*existing, *new_values]:
        normalized = normalize_term(str(value))
        if not normalized:
            continue
        key = normalized.casefold()
        if key in seen:
            continue
        seen.add(key)
        output.append(normalized)
        if len(output) >= limit:
            break
    return output


def learn_terms_from_text(profile: dict[str, Any], text: str) -> dict[str, Any]:
    matches = [normalize_term(match.group(0)) for match in TITLE_WORD_RE.finditer(text)]
    ignored = {"Transcript", "Sunday", "Church", "Jesus Christ"}
    counts = Counter(term for term in matches if term not in ignored and len(term) > 3)
    learned = [term for term, count in counts.most_common(25) if count >= 2]
    profile["learned_terms"] = merge_unique(profile.get("learned_terms", []), learned)
    return profile


def learn_from_video_titles(profile: dict[str, Any], titles: Iterable[str]) -> dict[str, Any]:
    combined = "\n".join(titles)
    return learn_terms_from_text(profile, combined)


def mark_archive_observations(
    profile: dict[str, Any],
    *,
    video_count: int,
    stream_count: int,
    deduped_count: int,
) -> dict[str, Any]:
    profile.setdefault("archive_observations", {})
    profile["archive_observations"].update(
        {
            "last_planned_at": datetime.now(timezone.utc).isoformat(),
            "known_video_count": video_count,
            "known_stream_count": stream_count,
            "deduped_count": deduped_count,
        }
    )
    return profile
