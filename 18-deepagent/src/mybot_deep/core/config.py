"""Configuration and hot-reload primitives for deepagent runtime."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, Field, model_validator
from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer


class LLMConfig(BaseModel):
    provider: str = "openai"
    model: str = "gpt-4o-mini"
    api_key: str = ""
    api_base: str | None = None


class ApiConfig(BaseModel):
    enabled: bool = True
    host: str = "127.0.0.1"
    port: int = 8000


class ChannelConfig(BaseModel):
    enabled: bool = False
    telegram_bot_token: str | None = None
    discord_bot_token: str | None = None


class SourceSessionConfig(BaseModel):
    session_id: str
    agent_id: str


class Config(BaseModel):
    workspace: Path
    llm: LLMConfig
    default_agent: str = "pickle"
    agents_path: Path = Path("agents")
    skills_path: Path = Path("skills")
    crons_path: Path = Path("crons")
    memories_path: Path = Path("memories")
    event_path: Path = Path(".event")
    history_path: Path = Path(".history")
    routing: dict[str, Any] = Field(default_factory=lambda: {"bindings": []})
    sources: dict[str, SourceSessionConfig] = Field(default_factory=dict)
    channels: ChannelConfig = Field(default_factory=ChannelConfig)
    api: ApiConfig = Field(default_factory=ApiConfig)
    heartbeat_seconds: int = 300
    checkpointer: Literal["memory", "sqlite"] = "memory"

    @model_validator(mode="after")
    def resolve_paths(self) -> "Config":
        for field_name in ("agents_path", "skills_path", "crons_path", "memories_path", "event_path", "history_path"):
            p = getattr(self, field_name)
            if not p.is_absolute():
                setattr(self, field_name, self.workspace / p)
        return self

    @classmethod
    def load(cls, workspace: Path) -> "Config":
        data = cls._load_merged(workspace)
        data["workspace"] = workspace
        return cls.model_validate(data)

    @classmethod
    def _load_merged(cls, workspace: Path) -> dict[str, Any]:
        merged: dict[str, Any] = {}
        for name in ("config.user.yaml", "config.runtime.yaml"):
            file = workspace / name
            if file.exists():
                with open(file, encoding="utf-8") as f:
                    merged = cls._deep_merge(merged, yaml.safe_load(f) or {})
        return merged

    @staticmethod
    def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
        out = dict(base)
        for key, value in override.items():
            if key in out and isinstance(out[key], dict) and isinstance(value, dict):
                out[key] = Config._deep_merge(out[key], value)
            else:
                out[key] = value
        return out

    def set_runtime(self, key: str, value: Any) -> None:
        runtime_file = self.workspace / "config.runtime.yaml"
        if runtime_file.exists():
            with open(runtime_file, encoding="utf-8") as f:
                data = yaml.safe_load(f) or {}
        else:
            data = {}
        target = data
        parts = key.split(".")
        for part in parts[:-1]:
            if part not in target or not isinstance(target[part], dict):
                target[part] = {}
            target = target[part]
        target[parts[-1]] = value.model_dump() if isinstance(value, BaseModel) else value
        with open(runtime_file, "w", encoding="utf-8") as f:
            yaml.safe_dump(data, f, allow_unicode=True, sort_keys=False)

    def reload(self) -> bool:
        try:
            new = Config.load(self.workspace)
            for name in Config.model_fields:
                setattr(self, name, getattr(new, name))
            return True
        except Exception:
            return False


class _ConfigHandler(FileSystemEventHandler):
    def __init__(self, config: Config):
        self.config = config

    def on_modified(self, event: Any) -> None:
        if not event.is_directory and event.src_path.endswith("config.user.yaml"):
            self.config.reload()


class ConfigReloader:
    def __init__(self, config: Config):
        self.config = config
        self.observer = Observer()

    def start(self) -> None:
        self.observer.schedule(_ConfigHandler(self.config), str(self.config.workspace), recursive=False)
        self.observer.start()

    def stop(self) -> None:
        self.observer.stop()
        self.observer.join()

