"""Interactive CLI chat mode."""

from __future__ import annotations

import asyncio

from rich.console import Console

from mybot_deep.core.context import SharedContext
from mybot_deep.core.deepagent_factory import create_runtime_agent, invoke_agent
from mybot_deep.tools.post_message import create_post_message_tool
from mybot_deep.tools.subagent_dispatch import create_subagent_dispatch_tool

console = Console()


async def run_chat(context: SharedContext, agent_id: str | None = None) -> None:
    current_agent = agent_id or context.config.default_agent
    source = "platform-cli:cli-user"
    session_id = context.affinity.get_or_create(source, current_agent)
    model = f"{context.config.llm.provider}:{context.config.llm.model}"
    skills = [str(context.config.skills_path)] if context.config.skills_path.exists() else None
    memory = ["/memories/"]
    agent = create_runtime_agent(
        workspace=context.config.workspace,
        model=model,
        agent_id=current_agent,
        source=source,
        llm_api_key=context.config.llm.api_key,
        llm_api_base=context.config.llm.api_base,
        tools=[
            create_post_message_tool(context, session_id),
            create_subagent_dispatch_tool(context, session_id),
        ],
        skills=skills,
        memory=memory,
    )
    console.print("[bold cyan]my-bot-deep[/bold cyan] готов. Введите `exit` для выхода.")
    while True:
        user_input = await asyncio.to_thread(input, "You: ")
        if user_input.strip().lower() in {"exit", "quit", "q"}:
            return
        response = await invoke_agent(agent, user_input, session_id)
        console.print(f"[green]{current_agent}:[/green] {response}")

