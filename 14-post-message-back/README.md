# Шаг 14: исходящее сообщение (post back)

> Агент может написать первым.

## Подготовка

Как в шаге 09:

```bash
cp default_workspace/config.example.yaml default_workspace/config.user.yaml
# Укажите API-ключ в config.user.yaml
```

## Что собираем

Агент инициирует сообщения пользователю, а не только отвечает — удобно для cron и напоминаний.

<img src="14-post-message-back.svg" align="center" width="100%" />

## Ключевые части

- **post_message_tool** — фабрика инструмента при включённых каналах
- **DeliveryWorker** — доставка OutboundEvent на платформы

[src/mybot/tools/post_message_tool.py](src/mybot/tools/post_message_tool.py)

```python
@tool(...)
async def post_message(content: str, session: "AgentSession") -> str:
    event = OutboundEvent(
        session_id=session.session_id,
        source=AgentEventSource(agent_id=session.agent.agent_def.id),
        content=content,
        timestamp=time.time(),
    )
    await context.eventbus.publish(event)
    return "Message queued for delivery"

return post_message
```

## Запуск

```bash
cd 14-post-message-back
uv run my-bot server

# В канале:

# You: Say Hi to me after 5 minutes.
# pickle: I've scheduled a one-time "Hi" for you in about 2 minutes. You'll hear from me shortly! *purrs* ✅

# примерно через 5 минут

# pickle: Hi there! 👋 Just wanted to pop in and say hello! Hope you're having a wonderful day!
```

## Заметки

Инструмент `post_message` в этой реализации доступен в контексте cron-задач.

## Дальше

[Шаг 15: диспетчеризация агентов](../15-agent-dispatch/) — субагенты и совместная работа
