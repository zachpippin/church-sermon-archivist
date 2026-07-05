# Start Here For Agents

This repository is designed so a church volunteer can point Codex, Cowork,
Hermes, or another coding agent at it and say: "Install this for our church."

## The Short Version

```bash
./Install.command
source .venv/bin/activate
church-sermon-archivist doctor
church-sermon-archivist setup
church-sermon-archivist plan-archive
church-sermon-archivist check
```

Then stop and show the volunteer:

- `reports/setup-followups.md`
- `reports/archive-plan.md`
- the selected candidate from `church-sermon-archivist check`

Ask before:

- running the first real archive with `church-sermon-archivist run`
- installing or loading the Sunday `launchd` job

## What To Tell The Volunteer

"This will not publish anything. It only creates local files on this Mac. It
will inspect your church website and YouTube channel, make a plan for older
sermons, and ask for a few church-specific terms so transcripts clean up
better."

## What Not To Do

- Do not ask for the church's YouTube password.
- Do not ask for website admin credentials.
- Do not set up cloud transcription.
- Do not use another project's YouTube or AI credentials.
- Do not batch-ingest the whole archive without a reviewed plan.
- Do not install a recurring job without explicit permission.

## If Something Fails

Run:

```bash
church-sermon-archivist doctor
```

Most failures are one of:

- Homebrew is not installed.
- `ffmpeg` is missing.
- `yt-dlp` is missing.
- local Whisper is missing.
- the YouTube channel URL is not configured.
- YouTube has not exposed the Sunday livestream archive yet.
