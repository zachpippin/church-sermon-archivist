from copy import deepcopy

from church_sermon_archivist.config import DEFAULT_CONFIG, DEFAULT_PROFILE
from church_sermon_archivist.youtube import YouTubeItem, choose_latest


def item(video_id: str, title: str, date: str, kind: str) -> YouTubeItem:
    return YouTubeItem(
        video_id=video_id,
        title=title,
        url=f"https://www.youtube.com/watch?v={video_id}",
        source=f"https://www.youtube.com/@church/{kind}s",
        upload_date=date,
        timestamp=None,
        duration=3600,
        live_status="was_live" if kind == "stream" else "not_live",
        kind=kind,
    )


def test_newer_livestream_beats_older_sermon_only_video():
    config = deepcopy(DEFAULT_CONFIG)
    profile = deepcopy(DEFAULT_PROFILE)
    items = [
        item("old", "Sermon - Matthew 5", "2026-06-28", "video"),
        item("new", "Sunday Worship Service", "2026-07-05", "stream"),
    ]

    selected, decision = choose_latest(items, config, profile)

    assert selected is not None
    assert selected.video_id == "new"
    assert decision == "livestream-needs-cut"


def test_same_day_sermon_only_video_beats_livestream():
    config = deepcopy(DEFAULT_CONFIG)
    profile = deepcopy(DEFAULT_PROFILE)
    items = [
        item("stream", "Sunday Worship Service", "2026-07-05", "stream"),
        item("sermon", "Sermon - Matthew 5", "2026-07-05", "video"),
    ]

    selected, decision = choose_latest(items, config, profile)

    assert selected is not None
    assert selected.video_id == "sermon"
    assert decision == "sermon"
