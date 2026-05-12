# Шаг 13: многослойные промпты

> Больше контекста в системном сообщении.

## Подготовка

Как в шаге 09:

```bash
cp default_workspace/config.example.yaml default_workspace/config.user.yaml
# Укажите API-ключ в config.user.yaml
```

## Что собираем

Системный промпт собирается из слоёв: идентичность, характер, воркспейс, рантайм и подсказка канала.

<img src="13-multi-layer-prompts.svg" align="center" width="100%" />

## Ключевые части

- **AgentDef** — поле `soul_md`
- **PromptBuilder** — сборка финального системного промпта

[src/mybot/core/agent_loader.py](src/mybot/core/agent_loader.py)

```python
class AgentDef(BaseModel):
    id: str
    name: str
    description: str = ""
    agent_md: str
    soul_md: str = ""  # NEW: Personality layer (optional)
    llm: LLMConfig
    allow_skills: bool = False
```

[src/mybot/core/prompt_builder.py](src/mybot/core/prompt_builder.py)
```python
class PromptBuilder:
    def build(self, state: "SessionState") -> str:
        layers = []

        # Layer 1: Identity
        layers.append(state.agent.agent_def.agent_md)

        # Layer 2: Soul (optional)
        if state.agent.agent_def.soul_md:
            layers.append(f"## Personality\n\n{state.agent.agent_def.soul_md}")

        # Layer 3: Bootstrap context (BOOTSTRAP.md + AGENTS.md + crons)
        bootstrap = self._load_bootstrap_context()
        if bootstrap:
            layers.append(bootstrap)

        # Layer 4: Runtime context
        layers.append(self._build_runtime_context(agent_id, timestamp))

        # Layer 5: Channel hint
        layers.append(self._build_channel_hint(source))

        return "\n\n".join(layers)
```

### Пример структуры воркспейса

- [default_workspace/agents/pickle/AGENT.md](../default_workspace/agents/pickle/AGENT.md) — роль, возможности, правила (YAML frontmatter)
- [default_workspace/agents/pickle/SOUL.md](../default_workspace/agents/pickle/SOUL.md) — тон и характер
- [default_workspace/BOOTSTRAP.md](../default_workspace/BOOTSTRAP.md) — устройство каталогов и шаблоны путей
- [default_workspace/AGENTS.md](../default_workspace/AGENTS.md) — список агентов и паттерны делегирования


## Запуск

```bash
cd 13-multi-layer-prompts
uv run my-bot server

# В канале:

# You: When are Where are we talking?
# pickle: Meow! Let me check... We're chatting right now via Telegram! *twitches ears*

# The current time is 2026-03-13 at 23:04:45. So we're here, in this conversation, happening in real-time. 🐱
```

## Заметка

Архитектуру можно расширять новыми слоями — например, **слой памяти** с релевантными фрагментами из прошлых разговоров.

## Дальше

[Шаг 14: исходящие сообщения от агента](../14-post-message-back/) — первое слово за агентом
