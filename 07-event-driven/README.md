# Шаг 07: событийная архитектура

> Агент за пределами CLI.

## Подготовка

Как в шаге 06:

```bash
cp default_workspace/config.example.yaml default_workspace/config.user.yaml
# Укажите ключи в config.user.yaml
```

## Что собираем

Крупный архитектурный сдвиг: шина событий отделяет источники сообщений от выполнения агента — основа для следующих шагов.

<img src="07-event-driven.svg" align="center" width="100%" />

## Ключевые части

- **EventBus** — центральный pub/sub
- **Events** — InboundEvent, OutboundEvent
- **Workers** — фоновые задачи по событиям
- **AgentWorker** — InboundEvent → сессия агента → OutboundEvent



[src/mybot/core/events.py](src/mybot/core/events.py)

```python
@dataclass
class InboundEvent(Event):
    session_id: str
    content: str
    retry_count: int = 0

@dataclass
class OutboundEvent(Event):
    session_id: str
    content: str
    error: str | None = None
```

[src/mybot/core/eventbus.py](src/mybot/core/eventbus.py)

```python
class EventBus(Worker):
    def subscribe(
        self, event_class: type[E], handler: Callable[[E], Awaitable[None]]
    ) -> None:
        """Subscribe a handler to an event class."""
        self._queue: asyncio.Queue[Event] = asyncio.Queue()

    def unsubscribe(self, handler: Handler) -> None:
        """Remove a handler from all subscriptions."""
        
    async def publish(self, event: Event) -> None:
        """Publish an event to the internal queue (non-blocking)."""
        await self._queue.put(event)

    async def run(self) -> None:
        """Process events from queue, starting with recovery."""
        logger.info("EventBus started")

        try:
            while True:
                event = await self._queue.get()
                try:
                    await self._dispatch(event)
                except Exception as e:
                    logger.error(f"Error dispatching event: {e}")
                finally:
                    self._queue.task_done()
        except asyncio.CancelledError:
            logger.info("EventBus stopping...")
            raise
```

[src/mybot/server/agent_worker.py](src/mybot/server/agent_worker.py)

```python
class AgentWorker(SubscriberWorker):
    def __init__(self, context):
        self.context.eventbus.subscribe(InboundEvent, self.dispatch_event)

    async def dispatch_event(self, event: InboundEvent):
        agent = Agent(agent_def, self.context)
        session = agent.resume_session(event.session_id)
        response = await session.chat(event.content)

        result = OutboundEvent(
            session_id=event.session_id,
            content=response,
        )
        await self.context.eventbus.publish(result)
```

## Запуск

Поведение для пользователя может не отличаться от предыдущего шага.

Нетерпеливым можно сразу перейти к [шагу 09: каналы](../09-channels/).

## Дальше

[Шаг 08: горячая перезагрузка конфига](../08-config-hot-reload/) — слияние конфигов и reload без рестарта
