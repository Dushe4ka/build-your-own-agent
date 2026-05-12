"""Durable event bus with recovery and ack semantics."""

from __future__ import annotations

import asyncio
import json
import os
from collections import defaultdict
from pathlib import Path
from typing import Awaitable, Callable, TypeVar

from mybot_deep.server.worker import Worker

from .events import Event, OutboundEvent, deserialize_event

E = TypeVar("E", bound=Event)
Handler = Callable[[Event], Awaitable[None]]


class EventBus(Worker):
    def __init__(self, context: object, event_path: Path):
        super().__init__(context)
        self._queue: asyncio.Queue[Event] = asyncio.Queue()
        self._subscribers: dict[type[Event], list[Handler]] = defaultdict(list)
        self.pending_dir = event_path / "pending"
        self.pending_dir.mkdir(parents=True, exist_ok=True)

    def subscribe(self, event_class: type[E], handler: Callable[[E], Awaitable[None]]) -> None:
        self._subscribers[event_class].append(handler)

    def unsubscribe(self, handler: Handler) -> None:
        for _, handlers in self._subscribers.items():
            if handler in handlers:
                handlers.remove(handler)

    async def publish(self, event: Event) -> None:
        await self._queue.put(event)

    async def run(self) -> None:
        await self._recover()
        while True:
            event = await self._queue.get()
            try:
                await self._persist_if_outbound(event)
                await self._notify(event)
            finally:
                self._queue.task_done()

    async def _notify(self, event: Event) -> None:
        handlers = self._subscribers.get(type(event), [])
        if not handlers:
            return
        await asyncio.gather(*(h(event) for h in handlers), return_exceptions=True)

    async def _persist_if_outbound(self, event: Event) -> None:
        if not isinstance(event, OutboundEvent):
            return
        name = f"{event.timestamp}_{event.session_id}.json"
        tmp = self.pending_dir / f".tmp.{os.getpid()}.{name}"
        final = self.pending_dir / name
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(json.dumps(event.to_dict(), ensure_ascii=False))
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, final)

    async def _recover(self) -> None:
        for item in self.pending_dir.glob("*.json"):
            with open(item, encoding="utf-8") as f:
                data = json.load(f)
            event = deserialize_event(data)
            await self._notify(event)

    def ack(self, event: Event) -> None:
        name = f"{event.timestamp}_{event.session_id}.json"
        file = self.pending_dir / name
        if file.exists():
            file.unlink()

