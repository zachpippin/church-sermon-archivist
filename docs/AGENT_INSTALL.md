# Agent Install Playbook

Use this when the volunteer has asked an agent to install the project.

## 1. Orient

Read:

- `AGENTS.md`
- `START_HERE_FOR_AGENTS.md`
- `docs/VOLUNTEER_WORKSHEET.md`

Then explain that the tool is local-only and will not publish anything.

## 2. Install

From the repo root:

```bash
./Install.command
```

If running in a non-interactive shell, use:

```bash
bash scripts/bootstrap_mac.sh
```

## 3. Diagnose

```bash
source .venv/bin/activate
church-sermon-archivist doctor
```

Fix missing tools before moving on.

## 4. Configure

Ask the worksheet questions, then run:

```bash
church-sermon-archivist setup
```

Review:

```bash
church-sermon-archivist plan-archive
church-sermon-archivist check
```

## 5. Stop For Human Confirmation

Show:

- `reports/setup-followups.md`
- `reports/archive-plan.md`
- the candidate selected by `church-sermon-archivist check`

Ask before running:

```bash
church-sermon-archivist run
```

Ask separately before running:

```bash
church-sermon-archivist install-launchd --load
```
