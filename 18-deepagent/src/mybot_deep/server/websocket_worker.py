"""WebSocket event broadcaster and ingress bridge."""

from __future__ import annotations

from typing import Any

from fastapi import WebSocket

from mybot_deep.core.events import InboundEvent, OutboundEvent
from mybot_deep.server.worker import SubscriberWorker


class WebSocketWorker(SubscriberWorker):
    def __init__(self, context, channel_worker):
        super().__init__(context)
        self.channel_worker = channel_worker
        self.clients: set[WebSocket] = set()
        self.context.eventbus.subscribe(InboundEvent, self.handle_event)
        self.context.eventbus.subscribe(OutboundEvent, self.handle_event)

    async def handle_connection(self, ws: WebSocket) -> None:
        self.clients.add(ws)
        try:
            while True:
                payload = await ws.receive_json()
                source = str(payload.get("source", "platform-ws:anonymous"))
                content = str(payload.get("content", ""))
                await self.channel_worker.publish_message(source, content)
        except Exception:
            self.clients.discard(ws)

    async def handle_event(self, event: Any) -> None:
        data = event.to_dict()
        for client in list(self.clients):
            try:
                await client.send_json(data)
            except Exception:
                self.clients.discard(client)

