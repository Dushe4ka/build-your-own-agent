"""Shared application context."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from mybot_deep.core.config import Config
from mybot_deep.core.eventbus import EventBus
from mybot_deep.core.routing import RoutingTable
from mybot_deep.core.session_store import SessionAffinityStore


@dataclass
class SharedContext:
    config: Config
    eventbus: EventBus
    routing: RoutingTable
    affinity: SessionAffinityStore
    agents_cache: dict[str, Any] = field(default_factory=dict)
    response_futures: dict[str, Any] = field(default_factory=dict)
    websocket_worker: Any = None


def build_context(workspace: Path) -> SharedContext:
    config = Config.load(workspace)
    return SharedContext(
        config=config,
        eventbus=EventBus(context=None, event_path=config.event_path),
        routing=RoutingTable(config),
        affinity=SessionAffinityStore(config),
    )

