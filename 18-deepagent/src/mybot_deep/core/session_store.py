"""Session affinity storage."""

from __future__ import annotations

import uuid

from mybot_deep.core.config import Config, SourceSessionConfig


class SessionAffinityStore:
    def __init__(self, config: Config):
        self.config = config

    def get_or_create(self, source: str, agent_id: str) -> str:
        cached = self.config.sources.get(source)
        if cached:
            return cached.session_id
        session_id = str(uuid.uuid4())
        self.config.sources[source] = SourceSessionConfig(session_id=session_id, agent_id=agent_id)
        self.config.set_runtime(f"sources.{source}", self.config.sources[source])
        return session_id

    def get_source_by_session(self, session_id: str) -> str | None:
        for source, cfg in self.config.sources.items():
            if cfg.session_id == session_id:
                return source
        return None

