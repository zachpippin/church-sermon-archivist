from __future__ import annotations

from pathlib import Path
from typing import Any

from .youtube import YouTubeItem, classify_item, sort_newest


def write_setup_report(path: Path, discovery: Any, questions: list[str]) -> None:
    lines = [
        "# Setup Follow-Up Notes",
        "",
        "Review these before trusting the first automated Sunday run.",
        "",
        "## Website Pages Checked",
        "",
    ]
    lines.extend(f"- {url}" for url in discovery.pages_checked)
    lines.extend(["", "## Sermon-Like Pages Found", ""])
    lines.extend(f"- {url}" for url in discovery.sermon_like_pages)
    lines.extend(["", "## YouTube Links Found", ""])
    lines.extend(f"- {url}" for url in discovery.youtube_links)
    lines.extend(["", "## Questions To Answer", ""])
    lines.extend(f"- [ ] {question}" for question in questions)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_archive_plan(path: Path, items: list[YouTubeItem], stats: dict[str, int], config: dict[str, Any], profile: dict[str, Any]) -> None:
    lines = [
        "# Sermon Archive Ingest Plan",
        "",
        "This is a planning document. It does not mean older sermons have been ingested yet.",
        "",
        "## Discovery Summary",
        "",
        f"- `/videos` entries: {stats.get('videos', 0)}",
        f"- `/streams` entries: {stats.get('streams', 0)}",
        f"- Deduplicated YouTube items: {stats.get('deduped', 0)}",
        "",
        "## Suggested Plan",
        "",
        "1. Review the classification table below.",
        "2. Add missing pastor names, sermon keywords, and non-sermon keywords to `church_profile.yml`.",
        "3. Run one recent sermon manually with `church-sermon-archivist run`.",
        "4. Ingest older sermons in small batches after the cleanup style looks right.",
        "",
        "## Recent Items",
        "",
        "| Date | Kind | Title | URL |",
        "|---|---|---|---|",
    ]
    for item in sort_newest(items)[:100]:
        kind = classify_item(item, config, profile)
        title = item.title.replace("|", "\\|")
        lines.append(f"| {item.upload_date or '?'} | {kind} | {title} | {item.url} |")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
