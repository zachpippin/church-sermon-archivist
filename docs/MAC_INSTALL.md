# Mac Install Guide

This guide is for a church volunteer using a Mac.

## 1. Install Command Line Tools

Open Terminal and run:

```bash
xcode-select --install
```

If macOS says the tools are already installed, that is fine.

## 2. Install Homebrew

Follow the instructions at <https://brew.sh>, then run:

```bash
brew install ffmpeg yt-dlp python@3.11
```

## 3. Install Local Whisper

The default setup expects a local command named `whisper`.

```bash
python3.11 -m pip install --upgrade pip
python3.11 -m pip install -U openai-whisper
```

This is local transcription. It does not send sermon audio to OpenAI.

## 4. Install This Tool

The easiest path is:

```bash
./Install.command
```

Manual path:

```bash
git clone https://github.com/zachpippin/church-sermon-archivist.git
cd church-sermon-archivist
python3.11 -m venv .venv
source .venv/bin/activate
pip install -e .
```

## 5. Configure The Church

```bash
church-sermon-archivist setup
church-sermon-archivist plan-archive
church-sermon-archivist check
```

Read `reports/setup-followups.md` and `reports/archive-plan.md`.

## 6. Install The Sunday Job

```bash
church-sermon-archivist install-launchd
```

This writes a LaunchAgent plist. Add `--load` when you are ready for macOS to
load it immediately:

```bash
church-sermon-archivist install-launchd --load
```
