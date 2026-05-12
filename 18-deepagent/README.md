# Шаг 18: DeepAgent Full Build

Полноценный агент на базе `deepagents` с гибридной архитектурой:

- нативные возможности Deep Agents (tools/skills/subagents/summarization/memory);
- кастомный server-event слой для channels/routing/cron/reliable delivery.

## Быстрый старт

```bash
cd 18-deepagent
uv sync
cp default_workspace/config.example.yaml default_workspace/config.user.yaml
uv run my-bot-deep chat
```

## Режимы

- `uv run my-bot-deep chat`
- `uv run my-bot-deep server`
