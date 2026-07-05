from __future__ import annotations

import html
import os
import sys
from pathlib import Path

from .util import slugify


def plist_label(church_name: str) -> str:
    slug = slugify(church_name, "church")
    return f"org.church-sermon-archivist.{slug}"


def render_plist(*, label: str, repo_dir: Path, config_path: Path, hour: int, minute: int) -> str:
    python = html.escape(sys.executable)
    module = "church_sermon_archivist.cli"
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
  "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>{html.escape(label)}</string>
  <key>WorkingDirectory</key>
  <string>{html.escape(str(repo_dir))}</string>
  <key>ProgramArguments</key>
  <array>
    <string>{python}</string>
    <string>-m</string>
    <string>{module}</string>
    <string>run</string>
    <string>--config</string>
    <string>{html.escape(str(config_path))}</string>
  </array>
  <key>EnvironmentVariables</key>
  <dict>
    <key>PATH</key>
    <string>{html.escape(str(repo_dir / ".venv" / "bin"))}:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin</string>
  </dict>
  <key>StartCalendarInterval</key>
  <dict>
    <key>Weekday</key>
    <integer>0</integer>
    <key>Hour</key>
    <integer>{hour}</integer>
    <key>Minute</key>
    <integer>{minute}</integer>
  </dict>
  <key>StandardOutPath</key>
  <string>{html.escape(str(repo_dir / "logs" / "launchd.out.log"))}</string>
  <key>StandardErrorPath</key>
  <string>{html.escape(str(repo_dir / "logs" / "launchd.err.log"))}</string>
</dict>
</plist>
"""


def install_plist(church_name: str, repo_dir: Path, config_path: Path, hour: int, minute: int) -> Path:
    label = plist_label(church_name)
    plist = render_plist(label=label, repo_dir=repo_dir, config_path=config_path, hour=hour, minute=minute)
    launch_agents = Path.home() / "Library" / "LaunchAgents"
    launch_agents.mkdir(parents=True, exist_ok=True)
    (repo_dir / "logs").mkdir(parents=True, exist_ok=True)
    path = launch_agents / f"{label}.plist"
    path.write_text(plist, encoding="utf-8")
    return path
