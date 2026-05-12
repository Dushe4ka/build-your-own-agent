"""Typed events for channel/server orchestration."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any


@dataclass
class Event:
    session_id: str
    source: str
    content: str
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> dict[str, Any]:
        return {
            "type": self.__class__.__name__,
            "session_id": self.session_id,
            "source": self.source,
            "content": self.content,
            "timestamp": self.timestamp,
        }


@dataclass
class InboundEvent(Event):
    retry_count: int = 0


@dataclass
class OutboundEvent(Event):
    error: str | None = None


@dataclass
class DispatchEvent(Event):
    parent_session_id: str = ""


@dataclass
class DispatchResultEvent(Event):
    error: str | None = None


@dataclass
class HeartbeatEvent(Event):
    pass


_MAP = {
    "InboundEvent": InboundEvent,
    "OutboundEvent": OutboundEvent,
    "DispatchEvent": DispatchEvent,
    "DispatchResultEvent": DispatchResultEvent,
    "HeartbeatEvent": HeartbeatEvent,
}


def deserialize_event(data: dict[str, Any]) -> Event:
    event_type = data.get("type", "")
    cls = _MAP.get(event_type)
    if cls is None:
        raise ValueError(f"Unknown event type: {event_type}")
    fields = cls.__dataclass_fields__.keys()
    kwargs = {k: v for k, v in data.items() if k in fields}
    return cls(**kwargs)

