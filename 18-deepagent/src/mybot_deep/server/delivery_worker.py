"""Outbound delivery with retry and chunking."""

from __future__ import annotations

import asyncio

from mybot_deep.core.events import OutboundEvent
from mybot_deep.server.worker import SubscriberWorker


class DeliveryWorker(SubscriberWorker):
    def __init__(self, context):
        super().__init__(context)
        self.context.eventbus.subscribe(OutboundEvent, self.handle_event)
        self.deliveries: asyncio.Queue[tuple[str, str]] = asyncio.Queue()

    async def handle_event(self, event: OutboundEvent) -> None:
        source = self.context.affinity.get_source_by_session(event.session_id) or "platform-cli:cli-user"
        for part in self._chunk(event.content):
            await self._deliver_with_retry(source, part)
        self.context.eventbus.ack(event)

    def _chunk(self, text: str, size: int = 3500) -> list[str]:
        if len(text) <= size:
            return [text]
        return [text[i : i + size] for i in range(0, len(text), size)]

    async def _deliver_with_retry(self, source: str, content: str) -> None:
        for attempt in range(3):
            try:
                await self.deliveries.put((source, content))
                return
            except Exception:
                await asyncio.sleep(0.5 * (attempt + 1))
        raise RuntimeError("Delivery failed after retries")

