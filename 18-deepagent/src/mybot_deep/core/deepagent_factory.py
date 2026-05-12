"""Deepagent runtime factory and invoke helpers."""

from __future__ import annotations

import asyncio
import os
from pathlib import Path
from typing import Any

from mybot_deep.core.prompt_builder import PromptBuilder


def _resolve_model_name(model: str) -> str:
    return model.split(":", 1)[1] if ":" in model else model


def _build_model_client(model: str, llm_api_key: str | None, llm_api_base: str | None) -> Any:
    provider = model.split(":", 1)[0] if ":" in model else ""
    model_name = _resolve_model_name(model)
    if provider != "openai":
        return model

    if llm_api_key:
        os.environ["OPENAI_API_KEY"] = llm_api_key
    if llm_api_base:
        os.environ["OPENAI_BASE_URL"] = llm_api_base

    # DeepSeek OpenAI-compatible API can return 404 for /responses.
    # Force Chat Completions API for this backend.
    if llm_api_base and "deepseek.com" in llm_api_base:
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=model_name,
            api_key=llm_api_key,
            base_url=llm_api_base,
            use_responses_api=False,
        )

    return model


def _read_agent_files(workspace: Path, agent_id: str) -> tuple[str, str | None]:
    agent_dir = workspace / "agents" / agent_id
    agent_md = agent_dir / "AGENT.md"
    soul_md = agent_dir / "SOUL.md"
    identity = agent_md.read_text(encoding="utf-8") if agent_md.exists() else f"You are agent {agent_id}."
    soul = soul_md.read_text(encoding="utf-8") if soul_md.exists() else None
    return identity, soul


def create_runtime_agent(
    *,
    workspace: Path,
    model: str,
    agent_id: str,
    source: str,
    llm_api_key: str | None = None,
    llm_api_base: str | None = None,
    tools: list[Any] | None = None,
    skills: list[str] | None = None,
    memory: list[str] | None = None,
    backend: Any = None,
    subagents: list[dict[str, Any]] | None = None,
) -> Any:
    from deepagents import create_deep_agent

    model_client = _build_model_client(model, llm_api_key, llm_api_base)

    runtime_store: Any = None
    if backend is None:
        try:
            from deepagents.backends import CompositeBackend, StateBackend, StoreBackend
            from langgraph.store.memory import InMemoryStore

            runtime_store = InMemoryStore()

            backend = CompositeBackend(
                default=StateBackend(),
                routes={
                    "/memories/": StoreBackend(
                        namespace=lambda _rt: ("memories", "default"),
                    )
                },
            )
        except Exception:
            backend = None

    identity, soul = _read_agent_files(workspace, agent_id)
    prompt = PromptBuilder(workspace).build(agent_id=agent_id, identity=identity, soul=soul, source=source)
    return create_deep_agent(
        model=model_client,
        tools=tools or [],
        system_prompt=prompt,
        skills=skills,
        memory=memory,
        backend=backend,
        subagents=subagents,
        store=runtime_store,
    )


async def invoke_agent(agent: Any, message: str, thread_id: str) -> str:
    payload = {"messages": [{"role": "user", "content": message}]}
    config = {"configurable": {"thread_id": thread_id}}
    if hasattr(agent, "ainvoke"):
        result = await agent.ainvoke(payload, config=config)
    else:
        result = await asyncio.to_thread(agent.invoke, payload, config)

    messages = result.get("messages", [])
    if messages:
        last = messages[-1]
        content = getattr(last, "content", None) or last.get("content", "")
        return str(content)
    return str(result)

