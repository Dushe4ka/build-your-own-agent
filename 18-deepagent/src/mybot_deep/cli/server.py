"""Server command entrypoint."""

from __future__ import annotations

import asyncio

from mybot_deep.core.context import SharedContext
from mybot_deep.server.server import Server


def run_server(context: SharedContext) -> None:
    asyncio.run(Server(context).run())

