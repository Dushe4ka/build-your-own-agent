# Шаг 03: персистентность

> Сохраняйте переписку.
Сохранение и восстановление истории, чтобы агент помнил прошлые сессии.

## Подготовка

Как в шаге 00:

```bash
cp default_workspace/config.example.yaml default_workspace/config.user.yaml
# Отредактируйте config.user.yaml и укажите API-ключ
```

## Что собираем

<img src="03-persistence.svg" align="center" width="100%" />

Структура на диске:

```
.history/
├── index.jsonl              # Метаданные сессий
└── sessions/
    └── {session_id}.jsonl   # Сообщения (файл на сессию)
```

## Ключевые части

- **.history/index.jsonl**: индекс сессий в формате JSONL
- **.history/sessions/{id}.jsonl**: сообщения сессии в JSONL



[src/mybot/core/history.py](src/mybot/core/history.py) — новый файл

```python
class HistoryStore:
    def create_session(self, agent_id: str, session_id: str) -> dict:
        """Create a new conversation session."""

    def save_message(self, session_id: str, message: HistoryMessage) -> None:
        """Save a message to history."""

    def get_messages(self, session_id: str) -> list[HistoryMessage]:
        """Get all messages for a session."""
```


## Запуск

```bash
cd 03-persistence
uv run my-bot chat

# Каждый запуск — новая сессия
# Сообщения пишутся в каталог .history/
```

## Дальше

[Шаг 04: слэш-команды](../04-slash-commands/) — явные команды в чате
