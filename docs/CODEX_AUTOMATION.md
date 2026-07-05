# Optional Codex Automation

The default automation is `launchd`, because a church volunteer can run it on a
Mac without learning agent tooling.

If you use Codex, this prompt is a safe starting point:

```text
You are running Church Sermon Archivist for our church.

Workspace: /path/to/church-sermon-archivist

Do not publish anything to our website or YouTube. Only create local archive
files. Run:

1. church-sermon-archivist check
2. If the candidate is the correct current sermon, run church-sermon-archivist run
3. Summarize:
   - YouTube source URL
   - Whether it used a sermon-only video or cut a livestream
   - Output folder
   - Any cleanup/style terms learned
   - Any manual review needed

If livestream cutting confidence is low, stop and report instead of guessing.
```

For unattended use, keep Codex out of the loop and use:

```bash
church-sermon-archivist install-launchd --load
```
