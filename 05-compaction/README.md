# Шаг 05: сжатие контекста (compaction)

> Упаковать историю и продолжить.

## Подготовка

Как в шаге 00:

```bash
cp default_workspace/config.example.yaml default_workspace/config.user.yaml
# Отредактируйте config.user.yaml и укажите API-ключ
```

## Что собираем

Длинные диалоги упираются в лимит контекста. Compaction суммирует старые сообщения и переводит диалог в «свежую» сессию с сохранённым смыслом.

<img src="05-compaction.svg" align="center" width="100%" />

- Превышен порог по токенам?
- Обрезаем слишком большие ответы инструментов.
- Всё ещё много?
- Суммируем старые сообщения.
- Переходим на новую сессию.


## Ключевые части

- **Оценка токенов**: `token_counter` из litellm
- **Стратегия усечения**: сначала большие tool results, затем суммаризация
- **Compaction**: свёртка старого диалога в начало новой сессии
- **Команды**: `/compact` (вручную), `/context` (статистика)



[src/mybot/core/context_guard.py](src/mybot/core/context_guard.py) — новый файл

```python
@dataclass
class ContextGuard:
    token_threshold: int = 160000  # 80% of 200k context

    def estimate_tokens(self, state: SessionState) -> int:
        return token_counter(model=state.agent.agent_def.llm.model, messages=state.build_messages())

    async def check_and_compact(self, state: SessionState) -> SessionState:
        token_count = 

        if self.estimate_tokens(state) < self.token_threshold:
            return state

        state.messages = self._truncate_large_tool_results(state.messages)

        if self.estimate_tokens(state) < self.token_threshold:
            return state

        return await self._compact_messages(state)
```

[src/mybot/core/agent.py](src/mybot/core/agent.py) — интеграция

```python
async def chat(self, message: str) -> str:
    # ... add user message ...

    while True:
        messages = self.state.build_messages()
        # Check and compact before LLM call
        self.state = await self.context_guard.check_and_compact(self.state)
        content, tool_calls = await self.agent.llm.chat(messages, tool_schemas)
```

## Запуск

```bash
cd 05-compaction
uv run my-bot chat

# You: /context
# **Messages:** 12
# **Tokens:** 15,420 (9.6% of 160,000 threshold)

# You: /compact
# ✓ Context compacted. 8 messages retained.
```

## Дальше

[Шаг 06: веб-инструменты](../06-web-tools/) — поиск и чтение URL
