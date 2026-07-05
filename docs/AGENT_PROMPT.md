# Copy/Paste Agent Prompt

Use this prompt with Codex, Cowork, Hermes, or a similar coding agent.

```text
I want you to install Church Sermon Archivist for our church on this Mac.

First read AGENTS.md and START_HERE_FOR_AGENTS.md in this repo.

Important boundaries:
- Do not publish anything to our website.
- Do not upload anything to YouTube.
- Do not ask for passwords or API keys.
- Use local Whisper only.
- Ask me the setup questions you need.
- Make an archive plan for older sermons, but do not batch-ingest them yet.
- Stop before the first real `run` unless I confirm the selected YouTube video.
- Stop before installing or loading launchd unless I explicitly approve it.

After setup, show me:
- doctor results
- the config/profile paths
- reports/setup-followups.md
- reports/archive-plan.md
- the next sermon candidate from `church-sermon-archivist check`
```
