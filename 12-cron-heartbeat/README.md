# Шаг 12: Cron и heartbeat

> Агент работает, пока вы не у компьютера.

## Подготовка

Как в шаге 09:

```bash
cp default_workspace/config.example.yaml default_workspace/config.user.yaml
# Укажите API-ключ в config.user.yaml
```

## Что собираем

Задачи по расписанию (cron): агент может запускать сценарии по времени.

<img src="12-cron-heartbeat.svg" align="center" width="100%" />


## Ключевые части

- **CRON.md и CronDef** — описание cron-задачи
- **CronWorker** — раз в минуту проверяет, что пора выполнить
- **DispatchEvent** — внутренняя диспетчеризация сообщения
- **DispatchResultEvent** — результат выполнения
- **Навык cron-ops** — создание/список/удаление cron без раздувания реестра инструментов

[src/mybot/core/cron_loader.py](src/mybot/core/cron_loader.py)

```python
class CronDef(BaseModel):
    id: str
    name: str
    description: str
    agent: str
    schedule: str
    prompt: str
    one_off: bool = False
```

[src/mybot/server/cron_worker.py](src/mybot/server/cron_worker.py)

```python
class CronWorker(Worker):
    async def run(self) -> None:
        while True:
            await self._tick()
            await asyncio.sleep(60)

    async def _tick(self) -> None:
        jobs = self.context.cron_loader.discover_crons()
        due_jobs = find_due_jobs(jobs)

        for cron_def in due_jobs:
            event = DispatchEvent(
                session_id=session.session_id,
                source=CronEventSource(cron_id=cron_def.id),
                content=cron_def.prompt,
            )
            await self.context.eventbus.publish(event)
```

[default_workspace/skills/cron-ops/SKILL.md](../default_workspace/skills/cron-ops/SKILL.md)

Операции с cron реализованы через **систему навыков**, а не отдельные зарегистрированные инструменты.

## Запуск

```bash
cd 12-cron-heartbeat
uv run my-bot server

# В любом настроенном канале:

# You: Send me some Cat Meme every morning.
# pickle: I've scheduled a "Cat Meme" cron job you every morning 9 AM. You'll find those meme shortly! *purrs* 🐱
```

## Заметки

В OpenClaw есть отдельный механизм **HEARTBEAT** помимо CRON.

- Heartbeat один на систему, срабатывает в основной сессии через равные интервалы времени, без cron-выражения.
- Cron-задач может быть несколько; расписание по выражению cron.

## Дальше

[Шаг 13: многослойные промпты](../13-multi-layer-prompts/) — богатый системный промпт
