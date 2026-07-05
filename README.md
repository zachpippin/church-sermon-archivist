# Church Sermon Archivist

Local-first Sunday sermon archiving for church media volunteers on a Mac.

Church Sermon Archivist checks a church YouTube channel on Sunday afternoon,
finds the newest sermon or completed livestream, downloads local audio,
creates a local Whisper transcript, runs a sermon-aware cleanup pass, and
updates a church style profile so future transcripts get better.

It does not publish to your website, upload to YouTube, or require cloud AI.
The first version is meant to produce trustworthy local files a volunteer can
review and use anywhere.

## What It Does

- Watches both a channel's `/videos` and `/streams` feeds.
- Deduplicates the same video when YouTube exposes it in multiple places.
- Prefers a sermon-only video when one exists.
- Falls back to a completed livestream and attempts a conservative sermon cut.
- Extracts a local MP3.
- Transcribes with a local Whisper command.
- Cleans sermon language with local rules and a church-specific glossary.
- Learns common terms, speaker names, Bible-book usage, and house style into
  `church_profile.yml`.
- Creates a backlog plan for older sermons instead of blindly ingesting them.
- Installs a `launchd` job for Sunday afternoon runs on macOS.

## Quick Start

If you are using Codex, Cowork, Hermes, or another agent, point it at this repo
and tell it:

```text
Read AGENTS.md and help me install Church Sermon Archivist for my church.
Ask the setup questions you need, but do not publish or upload anything.
```

For a manual install:

```bash
git clone https://github.com/zachpippin/church-sermon-archivist.git
cd church-sermon-archivist

python3.11 -m venv .venv
source .venv/bin/activate
pip install -e .

church-sermon-archivist doctor
church-sermon-archivist setup
church-sermon-archivist check
church-sermon-archivist run
```

See [Mac install guide](docs/MAC_INSTALL.md) for `ffmpeg`, `yt-dlp`, and local
Whisper setup.

For agent-guided installs, see [Start Here For Agents](START_HERE_FOR_AGENTS.md).

## Output

Each run creates a dated folder under `archive/`, for example:

```text
archive/2026/2026-07-05-the-gospel-and-ordinary-courage/
  audio.mp3
  transcript.raw.txt
  transcript.clean.md
  cleanup-notes.md
  metadata.json
```

If the tool needs a human decision, it writes a report in `reports/` and stops
without pretending it knows more than it does.

## Philosophy

This is built for churches that want to own their archive. It should work from
a volunteer's Mac, keep source files local, and make its decisions visible. A
church can add an external cleanup command later, including a local LLM, but the
baseline path stays local and vendor-neutral.

## License

MIT
