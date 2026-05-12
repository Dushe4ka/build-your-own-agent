"""Cron and heartbeat worker."""

from __future__ import annotations

import asyncio
from datetime import datetime, UTC
from pathlib import Path

from croniter import croniter

from mybot_deep.core.events import InboundEvent
from mybot_deep.server.worker import Worker


class CronWorker(Worker):
    def __init__(self, context):
        super().__init__(context)
        self._next_heartbeat = datetime.now(UTC).timestamp() + context.config.heartbeat_seconds

    async def run(self) -> None:
        while True:
            await self._tick_cron()
            await self._tick_heartbeat()
            await asyncio.sleep(60)

    async def _tick_cron(self) -> None:
        crons_path = Path(self.context.config.crons_path)
        if not crons_path.exists():
            return
        now = datetime.now(UTC)
        for cron_file in crons_path.glob("*/CRON.md"):
            schedule, prompt = self._parse_cron(cron_file)
            if not schedule or not prompt:
                continue
            if croniter.match(schedule, now):
                source = f"cron:{cron_file.parent.name}"
                agent_id = self.context.routing.resolve_agent(source)
                session_id = self.context.affinity.get_or_create(source, agent_id)
                await self.context.eventbus.publish(
                    InboundEvent(session_id=session_id, source=source, content=prompt)
                )

    async def _tick_heartbeat(self) -> None:
        now = datetime.now(UTC).timestamp()
        if now < self._next_heartbeat:
            return
        self._next_heartbeat = now + self.context.config.heartbeat_seconds
        source = "cron:heartbeat"
        agent_id = self.context.routing.resolve_agent(source)
        session_id = self.context.affinity.get_or_create(source, agent_id)
        await self.context.eventbus.publish(
            InboundEvent(session_id=session_id, source=source, content="Heartbeat event")
        )

    def _parse_cron(self, path: Path) -> tuple[str | None, str | None]:
        schedule = None
        prompt = None
        lines = path.read_text(encoding="utf-8").splitlines()
        for line in lines:
            if line.lower().startswith("schedule:"):
                schedule = line.split(":", 1)[1].strip().strip('"')
            if line.lower().startswith("prompt:"):
                prompt = line.split(":", 1)[1].strip().strip('"')
        return schedule, prompt

