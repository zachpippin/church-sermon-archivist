from __future__ import annotations

from copy import deepcopy
import os
import sys
import subprocess
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from .config import (
    CONFIG_FILE,
    DEFAULT_CONFIG,
    DEFAULT_PROFILE,
    ensure_dirs,
    load_config,
    load_profile,
    save_config,
    save_profile,
)
from .launchd import install_plist
from .pipeline import process_latest
from .profile import learn_from_video_titles, mark_archive_observations, merge_unique
from .reports import write_archive_plan, write_setup_report
from .util import resolve_executable
from .website import crawl_website
from .youtube import choose_latest, classify_item, discover_channel, sort_newest


app = typer.Typer(help="Local-first sermon archiving for church media volunteers.")
console = Console()


def config_option() -> Path:
    return Path(CONFIG_FILE)


def _status(ok: bool) -> str:
    return "[green]OK[/green]" if ok else "[red]Needs attention[/red]"


@app.command()
def doctor(
    config_path: Path = typer.Option(Path(CONFIG_FILE), "--config"),
    strict: bool = typer.Option(False, "--strict", help="Exit non-zero if required setup is missing."),
) -> None:
    """Check local tools, Python version, and church configuration."""
    config_exists = config_path.exists()
    config = load_config(config_path)
    whisper_command = str(config["transcription"].get("whisper_command", "whisper"))

    checks = [
        ("Python 3.10+", sys.version_info >= (3, 10), sys.version.split()[0]),
        ("Config file", config_exists, str(config_path)),
        ("Church name", bool(config["church"].get("name")), config["church"].get("name") or "missing"),
        (
            "YouTube channel URL",
            bool(config["church"].get("youtube_channel_url")),
            config["church"].get("youtube_channel_url") or "missing",
        ),
        ("Church website URL", bool(config["church"].get("website_url")), config["church"].get("website_url") or "missing"),
        ("yt-dlp", resolve_executable("yt-dlp") is not None, resolve_executable("yt-dlp") or "missing"),
        ("ffmpeg", resolve_executable("ffmpeg") is not None, resolve_executable("ffmpeg") or "missing"),
        ("ffprobe", resolve_executable("ffprobe") is not None, resolve_executable("ffprobe") or "missing"),
        (whisper_command, resolve_executable(whisper_command) is not None, resolve_executable(whisper_command) or "missing"),
    ]

    table = Table("Check", "Status", "Detail")
    for name, ok, detail in checks:
        table.add_row(name, _status(ok), str(detail))
    console.print(table)

    required_ok = all(ok for _name, ok, _detail in checks if _name not in {"Church website URL"})
    if not required_ok:
        console.print("Run [bold]church-sermon-archivist setup[/bold], then install missing tools from docs/MAC_INSTALL.md.")
        if strict:
            raise typer.Exit(1)


@app.command()
def setup(
    config_path: Path = typer.Option(Path(CONFIG_FILE), "--config", help="Where to write the config file."),
    non_interactive: bool = typer.Option(False, "--non-interactive", help="Write example files without prompts."),
) -> None:
    """Create config/profile files and ask the initial church-style questions."""
    config = deepcopy(DEFAULT_CONFIG)
    profile = deepcopy(DEFAULT_PROFILE)

    if non_interactive:
        save_config(config, config_path)
        save_profile(config, profile)
        console.print(f"Wrote example config to [bold]{config_path}[/bold].")
        return

    church_name = typer.prompt("Church name")
    website_url = typer.prompt("Church website URL", default="")
    youtube_url = typer.prompt("YouTube channel URL, for example https://www.youtube.com/@yourchurch", default="")
    timezone = typer.prompt("Timezone", default=config["church"]["timezone"])
    hour = typer.prompt("Sunday run hour, 24-hour local time", default=str(config["schedule"]["hour"]))
    minute = typer.prompt("Sunday run minute", default=str(config["schedule"]["minute"]))
    speakers = typer.prompt("Known pastors/speakers, comma-separated", default="")
    sermon_terms = typer.prompt("Words your church uses for sermons/messages, comma-separated", default="sermon,message,teaching")
    bible_translation = typer.prompt("Preferred Bible translation if you want one noted", default="")

    config["church"].update(
        {
            "name": church_name,
            "website_url": website_url,
            "youtube_channel_url": youtube_url,
            "timezone": timezone,
        }
    )
    config["schedule"]["hour"] = int(hour)
    config["schedule"]["minute"] = int(minute)
    config["youtube"]["sermon_keywords"] = [term.strip() for term in sermon_terms.split(",") if term.strip()]
    config["cleanup"]["preferred_bible_translation"] = bible_translation

    profile.update(
        {
            "church_name": church_name,
            "website_url": website_url,
            "youtube_channel_url": youtube_url,
            "known_speakers": [speaker.strip() for speaker in speakers.split(",") if speaker.strip()],
            "glossary": [church_name, *[speaker.strip() for speaker in speakers.split(",") if speaker.strip()]],
        }
    )
    ensure_dirs(config)

    discovery = crawl_website(website_url)
    youtube_links = [link for link in discovery.youtube_links if "youtube.com" in link or "youtu.be" in link]
    if youtube_links and not youtube_url:
        console.print("Found possible YouTube links:")
        for link in youtube_links[:5]:
            console.print(f"- {link}")

    questions = [
        "Does the channel usually publish a sermon-only video, or only a full service livestream?",
        "What words should never be treated as sermons, such as announcements or shorts?",
        "Are there church-specific names, ministries, or acronyms that Whisper often misspells?",
        "Where should reviewed transcripts be copied after this tool creates local files?",
    ]
    reports_dir = Path(config["paths"]["reports_dir"])
    write_setup_report(reports_dir / "setup-followups.md", discovery, questions)

    if youtube_url:
        try:
            items, stats = discover_channel(youtube_url)
            profile = learn_from_video_titles(profile, [item.title for item in items])
            profile = mark_archive_observations(
                profile,
                video_count=stats["videos"],
                stream_count=stats["streams"],
                deduped_count=stats["deduped"],
            )
            write_archive_plan(reports_dir / "archive-plan.md", items, stats, config, profile)
            console.print("Wrote [bold]reports/archive-plan.md[/bold] from the channel history.")
        except Exception as exc:
            console.print(f"[yellow]Could not build archive plan during setup:[/yellow] {exc}")

    save_config(config, config_path)
    save_profile(config, profile)
    console.print(f"Wrote [bold]{config_path}[/bold] and [bold]{config['paths']['profile_path']}[/bold].")
    console.print("Review [bold]reports/setup-followups.md[/bold] before trusting automation.")


@app.command()
def check(config_path: Path = typer.Option(Path(CONFIG_FILE), "--config")) -> None:
    """Check YouTube and show what the next run would process."""
    config = load_config(config_path)
    profile = load_profile(config)
    items, stats = discover_channel(config["church"]["youtube_channel_url"])
    item, decision = choose_latest(items, config, profile)

    console.print(f"Found {stats['videos']} videos, {stats['streams']} streams, {stats['deduped']} deduped items.")
    if item is None:
        console.print("[red]No candidate found.[/red]")
        return
    console.print(f"Next candidate: [bold]{item.title}[/bold]")
    console.print(f"Decision: {decision}")
    console.print(item.url)


@app.command("plan-archive")
def plan_archive(config_path: Path = typer.Option(Path(CONFIG_FILE), "--config")) -> None:
    """Discover older YouTube items and write a backlog ingest plan."""
    config = load_config(config_path)
    profile = load_profile(config)
    ensure_dirs(config)
    items, stats = discover_channel(config["church"]["youtube_channel_url"])
    profile = learn_from_video_titles(profile, [item.title for item in items])
    profile = mark_archive_observations(
        profile,
        video_count=stats["videos"],
        stream_count=stats["streams"],
        deduped_count=stats["deduped"],
    )
    save_profile(config, profile)
    plan_path = Path(config["paths"]["reports_dir"]) / "archive-plan.md"
    write_archive_plan(plan_path, items, stats, config, profile)
    console.print(f"Wrote [bold]{plan_path}[/bold].")


@app.command()
def run(config_path: Path = typer.Option(Path(CONFIG_FILE), "--config")) -> None:
    """Process the newest sermon candidate into local audio and transcript files."""
    config = load_config(config_path)
    profile = load_profile(config)
    ensure_dirs(config)
    folder, metadata, profile = process_latest(config, profile)
    save_profile(config, profile)
    console.print(f"Archived [bold]{metadata['title']}[/bold]")
    console.print(f"Output: [bold]{folder}[/bold]")


@app.command("install-launchd")
def install_launchd_cmd(
    config_path: Path = typer.Option(Path(CONFIG_FILE), "--config"),
    load: bool = typer.Option(False, "--load", help="Run launchctl bootstrap after writing the plist."),
) -> None:
    """Install a Sunday afternoon launchd job for the current user."""
    config = load_config(config_path)
    hour = int(config["schedule"]["hour"])
    minute = int(config["schedule"]["minute"])
    plist_path = install_plist(
        config["church"]["name"] or "church",
        Path.cwd(),
        config_path.resolve(),
        hour,
        minute,
    )
    console.print(f"Wrote [bold]{plist_path}[/bold].")
    if load:
        subprocess.run(["launchctl", "bootstrap", f"gui/{os.getuid()}", str(plist_path)], check=False)
        console.print("Asked launchd to load the job. Check logs/ after the next run.")


@app.command("recent")
def recent(config_path: Path = typer.Option(Path(CONFIG_FILE), "--config"), limit: int = 12) -> None:
    """Show recent deduped YouTube items and their classification."""
    config = load_config(config_path)
    profile = load_profile(config)
    items, _stats = discover_channel(config["church"]["youtube_channel_url"])
    table = Table("Date", "Kind", "Title")
    for item in sort_newest(items)[:limit]:
        table.add_row(item.upload_date or "?", classify_item(item, config, profile), item.title)
    console.print(table)


if __name__ == "__main__":
    app()
