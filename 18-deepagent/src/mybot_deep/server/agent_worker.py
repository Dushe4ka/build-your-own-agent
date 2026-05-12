"""Deepagent execution worker."""

from __future__ import annotations

import asyncio
import json

from mybot_deep.core.deepagent_factory import create_runtime_agent, invoke_agent
from mybot_deep.core.events import DispatchEvent, DispatchResultEvent, InboundEvent, OutboundEvent
from mybot_deep.server.worker import SubscriberWorker
from mybot_deep.tools.post_message import create_post_message_tool
from mybot_deep.tools.subagent_dispatch import create_subagent_dispatch_tool


class AgentWorker(SubscriberWorker):
    def __init__(self, context):
        super().__init__(context)
        self.semaphores: dict[str, asyncio.Semaphore] = {}
        self.context.eventbus.subscribe(InboundEvent, self.handle_inbound)
        self.context.eventbus.subscribe(DispatchEvent, self.handle_dispatch)

    def _sem(self, agent_id: str) -> asyncio.Semaphore:
        if agent_id not in self.semaphores:
            self.semaphores[agent_id] = asyncio.Semaphore(4)
        return self.semaphores[agent_id]

    def _agent(self, agent_id: str, source: str, session_id: str):
        key = f"{agent_id}:{source}"
        if key in self.context.agents_cache:
            return self.context.agents_cache[key]
        model = f"{self.context.config.llm.provider}:{self.context.config.llm.model}"
        skills = [str(self.context.config.skills_path)] if self.context.config.skills_path.exists() else None
        agent = create_runtime_agent(
            workspace=self.context.config.workspace,
            model=model,
            agent_id=agent_id,
            source=source,
            llm_api_key=self.context.config.llm.api_key,
            llm_api_base=self.context.config.llm.api_base,
            tools=[
                create_post_message_tool(self.context, session_id),
                create_subagent_dispatch_tool(self.context, session_id),
            ],
            skills=skills,
            memory=["/memories/"],
        )
        self.context.agents_cache[key] = agent
        return agent

    async def handle_inbound(self, event: InboundEvent) -> None:
        agent_id = self.context.routing.resolve_agent(event.source)
        async with self._sem(agent_id):
            agent = self._agent(agent_id, event.source, event.session_id)
            content = await invoke_agent(agent, event.content, event.session_id)
            await self.context.eventbus.publish(
                OutboundEvent(session_id=event.session_id, source=f"agent:{agent_id}", content=content)
            )

    async def handle_dispatch(self, event: DispatchEvent) -> None:
        try:
            payload = json.loads(event.content)
            target_agent = payload["agent_id"]
            task = payload["task"]
        except Exception as exc:
            await self.context.eventbus.publish(
                DispatchResultEvent(
                    session_id=event.session_id,
                    source="agent:dispatch",
                    content="",
                    error=f"Invalid dispatch payload: {exc}",
                )
            )
            return

        async with self._sem(target_agent):
            agent = self._agent(target_agent, f"agent:{target_agent}", event.session_id)
            result = await invoke_agent(agent, task, event.session_id)
            await self.context.eventbus.publish(
                DispatchResultEvent(
                    session_id=event.session_id,
                    source=f"agent:{target_agent}",
                    content=result,
                )
            )

