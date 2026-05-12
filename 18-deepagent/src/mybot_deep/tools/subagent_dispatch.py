"""Tool-compatible dispatch bridge."""

from __future__ import annotations

import asyncio
import json
import uuid

from mybot_deep.core.events import DispatchEvent, DispatchResultEvent


def create_subagent_dispatch_tool(context, parent_session_id: str):
    async def subagent_dispatch(agent_id: str, task: str) -> str:
        """Dispatch task to another agent and wait for its result."""
        session_id = str(uuid.uuid4())
        loop = asyncio.get_running_loop()
        future: asyncio.Future[str] = loop.create_future()

        async def handle(event: DispatchResultEvent) -> None:
            if event.session_id != session_id:
                return
            if event.error:
                future.set_exception(RuntimeError(event.error))
            else:
                future.set_result(event.content)

        context.eventbus.subscribe(DispatchResultEvent, handle)
        try:
            payload = json.dumps({"agent_id": agent_id, "task": task}, ensure_ascii=False)
            await context.eventbus.publish(
                DispatchEvent(
                    session_id=session_id,
                    parent_session_id=parent_session_id,
                    source="agent:dispatch",
                    content=payload,
                )
            )
            result = await future
        finally:
            context.eventbus.unsubscribe(handle)

        return json.dumps({"session_id": session_id, "result": result}, ensure_ascii=False)

    return subagent_dispatch

