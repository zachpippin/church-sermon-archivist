# Agent Instructions

You are helping a church volunteer install and run Church Sermon Archivist.
Assume the user is not a developer. Keep the workflow calm, explicit, and
reversible.

## Product Boundary

This tool only creates local files:

- local sermon audio
- local raw transcript
- local cleaned transcript
- local metadata and reports
- a local church style profile

Do not publish to a church website, upload to YouTube, delete existing media,
or ask for passwords/API keys. Do not use cloud LLMs unless the user explicitly
configures an external cleanup command.

## First Actions

1. Read this file and `START_HERE_FOR_AGENTS.md`.
2. Run `church-sermon-archivist doctor` if the package is installed.
3. If the package is not installed, follow `docs/MAC_INSTALL.md` or run
   `./Install.command` from the repo root.
4. Ask only the minimum clarifying questions listed below.
5. Run `church-sermon-archivist setup`.
6. Run `church-sermon-archivist plan-archive`.
7. Run `church-sermon-archivist check`.
8. Do not run `church-sermon-archivist run` until the user confirms the
   selected YouTube candidate is the sermon they expect.
9. Do not run `church-sermon-archivist install-launchd --load` until the user
   explicitly approves an automatic Sunday run.

## Clarifying Questions

Ask for these if they are not already known:

- Church name.
- Church website URL.
- YouTube channel URL.
- Local timezone.
- Sunday afternoon run time.
- Known pastor/speaker names.
- Words the church uses for sermons, such as sermon, message, teaching, homily.
- Words to ignore, such as shorts, announcements, promos, midweek updates.
- Preferred Bible translation, if any.
- Whether the channel usually posts sermon-only videos, full service
  livestreams, or both.

Optional follow-ups:

- Where should reviewed files be copied after the tool creates them?
- Are there ministry names, acronyms, or local names Whisper often misspells?
- Should the agent install the `launchd` job now or leave that for later?

## Safe Commands

Use these commands from the repo root:

```bash
source .venv/bin/activate
church-sermon-archivist doctor
church-sermon-archivist setup
church-sermon-archivist plan-archive
church-sermon-archivist check
church-sermon-archivist recent
```

Run only after confirmation:

```bash
church-sermon-archivist run
church-sermon-archivist install-launchd
church-sermon-archivist install-launchd --load
```

## Expected Deliverables

At the end of an install, report:

- Whether local tools are installed.
- Config path and profile path.
- Archive plan path.
- Next YouTube candidate and why it was selected.
- Whether Sunday automation is installed and loaded.
- Any follow-up questions the volunteer should answer before the first real run.
