from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any

from dateutil import parser as date_parser

from .util import read_json_lines, resolve_executable, run_command


@dataclass(frozen=True)
class YouTubeItem:
    video_id: str
    title: str
    url: str
    source: str
    upload_date: str
    timestamp: int | None
    duration: int | None
    live_status: str
    kind: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def channel_endpoints(channel_url: str) -> list[str]:
    base = channel_url.strip().rstrip("/")
    if not base:
        return []
    if base.endswith("/videos") or base.endswith("/streams"):
        root = base.rsplit("/", 1)[0]
    else:
        root = base
    return [f"{root}/videos", f"{root}/streams"]


def _date_from_entry(entry: dict[str, Any]) -> tuple[str, int | None]:
    timestamp = entry.get("timestamp")
    if isinstance(timestamp, (int, float)):
        dt = datetime.fromtimestamp(int(timestamp), tz=timezone.utc)
        return dt.date().isoformat(), int(timestamp)

    upload_date = entry.get("upload_date")
    if isinstance(upload_date, str) and len(upload_date) == 8:
        return f"{upload_date[:4]}-{upload_date[4:6]}-{upload_date[6:]}", None

    release_timestamp = entry.get("release_timestamp")
    if isinstance(release_timestamp, (int, float)):
        dt = datetime.fromtimestamp(int(release_timestamp), tz=timezone.utc)
        return dt.date().isoformat(), int(release_timestamp)

    return "", None


def discover_endpoint(endpoint: str, yt_dlp: str = "yt-dlp") -> list[YouTubeItem]:
    yt_dlp_command = resolve_executable(yt_dlp) or yt_dlp
    completed = run_command(
        [
            yt_dlp_command,
            "--flat-playlist",
            "--dump-json",
            "--no-warnings",
            endpoint,
        ]
    )
    items: list[YouTubeItem] = []
    for entry in read_json_lines(completed.stdout):
        video_id = str(entry.get("id") or "")
        if not video_id:
            continue
        title = str(entry.get("title") or "Untitled")
        upload_date, timestamp = _date_from_entry(entry)
        url = str(entry.get("webpage_url") or f"https://www.youtube.com/watch?v={video_id}")
        source_kind = "stream" if endpoint.rstrip("/").endswith("/streams") else "video"
        live_status = str(entry.get("live_status") or "")
        items.append(
            YouTubeItem(
                video_id=video_id,
                title=title,
                url=url,
                source=endpoint,
                upload_date=upload_date,
                timestamp=timestamp,
                duration=entry.get("duration"),
                live_status=live_status,
                kind=source_kind,
            )
        )
    return items


def discover_channel(channel_url: str, yt_dlp: str = "yt-dlp") -> tuple[list[YouTubeItem], dict[str, int]]:
    all_items: list[YouTubeItem] = []
    stats = {"videos": 0, "streams": 0, "deduped": 0}
    for endpoint in channel_endpoints(channel_url):
        endpoint_items = discover_endpoint(endpoint, yt_dlp=yt_dlp)
        if endpoint.endswith("/videos"):
            stats["videos"] = len(endpoint_items)
        else:
            stats["streams"] = len(endpoint_items)
        all_items.extend(endpoint_items)

    deduped: dict[str, YouTubeItem] = {}
    for item in all_items:
        existing = deduped.get(item.video_id)
        if existing is None:
            deduped[item.video_id] = item
            continue
        # Prefer the /videos view for a sermon-only upload; otherwise keep the
        # richer stream item if that is all we have.
        if existing.kind == "stream" and item.kind == "video":
            deduped[item.video_id] = item
    stats["deduped"] = len(deduped)
    return list(deduped.values()), stats


def classify_item(item: YouTubeItem, config: dict[str, Any], profile: dict[str, Any]) -> str:
    if item.live_status in {"is_live", "is_upcoming"}:
        return "ignore"

    title = item.title.casefold()
    non_sermon = config["youtube"].get("non_sermon_keywords", [])
    if any(keyword.casefold() in title for keyword in non_sermon):
        return "ignore"

    sermon_keywords = [
        *config["youtube"].get("sermon_keywords", []),
        profile.get("preferred_terms", {}).get("sermon", ""),
    ]
    if any(keyword and keyword.casefold() in title for keyword in sermon_keywords):
        return "sermon"

    livestream_keywords = config["youtube"].get("livestream_keywords", [])
    if item.kind == "stream" or any(keyword.casefold() in title for keyword in livestream_keywords):
        return "livestream"

    return "unknown"


def sort_newest(items: list[YouTubeItem]) -> list[YouTubeItem]:
    def key(item: YouTubeItem) -> tuple[int, str]:
        if item.timestamp:
            return item.timestamp, item.upload_date
        if item.upload_date:
            try:
                dt = date_parser.parse(item.upload_date)
                return int(dt.timestamp()), item.upload_date
            except (ValueError, TypeError, OverflowError):
                pass
        return 0, item.title

    return sorted(items, key=key, reverse=True)


def choose_latest(items: list[YouTubeItem], config: dict[str, Any], profile: dict[str, Any]) -> tuple[YouTubeItem | None, str]:
    classified = [(item, classify_item(item, config, profile)) for item in sort_newest(items)]
    candidates = [(item, kind) for item, kind in classified if kind != "ignore"]
    if not candidates:
        return None, "none"

    newest, newest_kind = candidates[0]
    if newest_kind == "sermon":
        return newest, "sermon"

    same_service_sermons = [
        item for item, kind in candidates
        if kind == "sermon" and item.upload_date and item.upload_date == newest.upload_date
    ]
    if same_service_sermons:
        return same_service_sermons[0], "sermon"

    if newest_kind == "livestream" and config["cutting"].get("enabled", True):
        return newest, "livestream-needs-cut"

    sermon_items = [item for item, kind in candidates if kind == "sermon"]
    if sermon_items:
        return sermon_items[0], "sermon"

    if candidates:
        return candidates[0][0], "unknown"
    return None, "none"
