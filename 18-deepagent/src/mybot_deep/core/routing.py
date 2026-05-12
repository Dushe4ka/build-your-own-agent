"""Source-aware routing with exact/regex/wildcard tiers."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Pattern

from mybot_deep.core.config import Config


@dataclass
class Binding:
    agent: str
    value: str
    tier: int
    pattern: Pattern[str]

    @classmethod
    def build(cls, agent: str, value: str) -> "Binding":
        tier = 0
        if "*" in value:
            value = value.replace("*", ".*")
            tier = 2
        elif any(c in value for c in ".+?[]()|^$"):
            tier = 1
        return cls(agent=agent, value=value, tier=tier, pattern=re.compile(f"^{value}$"))


class RoutingTable:
    def __init__(self, config: Config):
        self.config = config

    def _bindings(self) -> list[Binding]:
        items = self.config.routing.get("bindings", [])
        built = [Binding.build(b["agent"], b["value"]) for b in items]
        return sorted(built, key=lambda x: x.tier)

    def resolve_agent(self, source: str) -> str:
        for binding in self._bindings():
            if binding.pattern.match(source):
                return binding.agent
        return self.config.default_agent

