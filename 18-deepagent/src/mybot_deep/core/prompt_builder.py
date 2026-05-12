"""Layered prompt builder: Identity -> Soul -> Bootstrap -> Runtime -> ChannelHint."""

from __future__ import annotations

from datetime import datetime, UTC
from pathlib import Path


class PromptBuilder:
    def __init__(self, workspace: Path):
        self.workspace = workspace

    def build(
        self,
        agent_id: str,
        identity: str,
        soul: str | None = None,
        source: str | None = None,
    ) -> str:
        layers: list[str] = [identity]
        if soul:
            layers.append(f"## Soul\n\n{soul}")

        for file_name in ("BOOTSTRAP.md", "AGENTS.md"):
            p = self.workspace / file_name
            if p.exists():
                layers.append(p.read_text(encoding="utf-8"))

        now = datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S UTC")
        layers.append(f"## Runtime\n\nagent_id={agent_id}\ntimestamp={now}")
        if source:
            layers.append(f"## ChannelHint\n\nsource={source}")
        return "\n\n".join(layers)

