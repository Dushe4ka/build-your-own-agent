"""Server orchestrator."""

from __future__ import annotations

import asyncio

import uvicorn

from mybot_deep.core.config import ConfigReloader
from mybot_deep.server.agent_worker import AgentWorker
from mybot_deep.server.app import create_app
from mybot_deep.server.channel_worker import ChannelWorker
from mybot_deep.server.cron_worker import CronWorker
from mybot_deep.server.delivery_worker import DeliveryWorker
from mybot_deep.server.websocket_worker import WebSocketWorker


class Server:
    def __init__(self, context):
        self.context = context
        self.config_reloader = ConfigReloader(context.config)
        self.channel_worker = ChannelWorker(context)
        self.workers = []
        self._api_task: asyncio.Task[None] | None = None

    async def run(self) -> None:
        self.config_reloader.start()
        self._setup_workers()
        for worker in self.workers:
            worker.start()
        if self.context.config.api.enabled:
            self._api_task = asyncio.create_task(self._run_api())
        await self._monitor()

    def _setup_workers(self) -> None:
        ws_worker = WebSocketWorker(self.context, self.channel_worker)
        self.context.websocket_worker = ws_worker
        self.workers = [
            self.context.eventbus,
            self.channel_worker,
            AgentWorker(self.context),
            DeliveryWorker(self.context),
            CronWorker(self.context),
            ws_worker,
        ]

    async def _monitor(self) -> None:
        while True:
            for worker in self.workers:
                if worker.has_crashed():
                    worker.start()
            await asyncio.sleep(5)

    async def _run_api(self) -> None:
        app = create_app(self.context)
        server = uvicorn.Server(
            uvicorn.Config(
                app,
                host=self.context.config.api.host,
                port=self.context.config.api.port,
            )
        )
        await server.serve()

