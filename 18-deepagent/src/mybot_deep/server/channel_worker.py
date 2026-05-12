"""Channel ingress worker.

Current implementation keeps a CLI-like ingress queue.
Telegram/Discord adapters can publish into this queue.
"""

from __future__ import annotations

import asyncio

from mybot_deep.core.events import InboundEvent
from mybot_deep.server.worker import Worker


class ChannelWorker(Worker):
    def __init__(self, context):
        super().__init__(context)
        self.ingress: asyncio.Queue[tuple[str, str]] = asyncio.Queue()

    async def publish_message(self, source: str, message: str) -> None:
        await self.ingress.put((source, message))

    async def run(self) -> None:
        while True:
            source, message = await self.ingress.get()
            agent_id = self.context.routing.resolve_agent(source)
            session_id = self.context.affinity.get_or_create(source, agent_id)
            await self.context.eventbus.publish(
                InboundEvent(session_id=session_id, source=source, content=message)
            )
            self.ingress.task_done()

