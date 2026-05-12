# Шаг 16: контроль параллелизма

> Слишком много копий агента одновременно?

## Подготовка

Как в шаге 09:

```bash
cp default_workspace/config.example.yaml default_workspace/config.user.yaml
# Укажите API-ключ в config.user.yaml
```

## Что собираем

Ограничение числа одновременных запусков одного агента, чтобы не исчерпать ресурсы.

<img src="16-concurrency-control.svg" align="center" width="100%" />

## Ключевые части

- **AgentDef.max_concurrency** — лимит на агента
- **Семафор** — блокировка при достижении лимита


[src/mybot/server/agent_worker.py](src/mybot/server/agent_worker.py)

```python
class AgentWorker(SubscriberWorker):
    def __init__(self, context: "SharedContext"):
        super().__init__(context)
        self._semaphores: dict[str, asyncio.Semaphore] = {}

    async def exec_session(self, event, agent_def: "AgentDef") -> None:
        sem = self._get_or_create_semaphore(agent_def)

        async with sem:  # Blocks if limit reached
            # ... execute session ...

        self._maybe_cleanup_semaphores(agent_def)

    def _get_or_create_semaphore(self, agent_def: "AgentDef") -> asyncio.Semaphore:
        if agent_def.id not in self._semaphores:
            self._semaphores[agent_def.id] = asyncio.Semaphore(
                agent_def.max_concurrency
            )
        return self._semaphores[agent_def.id]
```

## Запуск

У `Cookie` задан `max_concurrency: 1`; два параллельных запроса из разных источников (не CLI) должны проявить ограничение.

## Заметка

Параллелизм можно резать по-разному:

- **По агенту** (как здесь) — лимит на тип агента при тяжёлых задачах или квотах API.
- **По источнику** — защита от злоупотребления одним клиентом.
- **По приоритету** — разные лимиты для разных классов задач.

## Дальше

[Шаг 17: память](../17-memory/) — долговременные знания
