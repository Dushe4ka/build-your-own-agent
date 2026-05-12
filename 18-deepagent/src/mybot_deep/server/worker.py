"""Worker lifecycle primitives."""

from __future__ import annotations

import asyncio
from abc import ABC, abstractmethod
from typing import Any


class Worker(ABC):
    def __init__(self, context: Any):
        self.context = context
        self._task: asyncio.Task[None] | None = None

    @abstractmethod
    async def run(self) -> None:
        raise NotImplementedError

    def start(self) -> None:
        self._task = asyncio.create_task(self.run())

    async def stop(self) -> None:
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass

    def has_crashed(self) -> bool:
        return self._task is not None and self._task.done() and not self._task.cancelled()


class SubscriberWorker(Worker):
    async def run(self) -> None:
        try:
            await asyncio.Future()
        except asyncio.CancelledError:
            return

