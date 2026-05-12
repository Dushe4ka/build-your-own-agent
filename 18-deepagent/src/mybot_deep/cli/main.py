"""Typer CLI for my-bot-deep."""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console

from mybot_deep.cli.chat import run_chat
from mybot_deep.cli.server import run_server
from mybot_deep.core.context import build_context

app = typer.Typer(name="my-bot-deep", help="DeepAgent-based AI assistant")
console = Console()


@app.command("chat")
def chat(
    workspace: Annotated[str, typer.Option("--workspace", "-w")] = "../default_workspace",
    agent: Annotated[str | None, typer.Option("--agent", "-a")] = None,
) -> None:
    ctx = build_context(Path(workspace))
    asyncio.run(run_chat(ctx, agent))


@app.command("server")
def server(
    workspace: Annotated[str, typer.Option("--workspace", "-w")] = "../default_workspace",
) -> None:
    ctx = build_context(Path(workspace))
    run_server(ctx)


if __name__ == "__main__":
    app()

