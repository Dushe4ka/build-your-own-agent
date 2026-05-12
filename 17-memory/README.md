# Шаг 17: память

> Запомни меня!

## Подготовка

Как в шаге 09:

```bash
cp default_workspace/config.example.yaml default_workspace/config.user.yaml
# Укажите API-ключ в config.user.yaml
```

## Что собираем

Долговременная память сквозь разные разговоры.

```
pickle: @cookie Do you know <topic> about user?
cookie: Yes, <content>.
```

## Ключевые части

- **Агент памяти** — отдельный агент для хранения и выборки
- [default_workspace/agents/cookie/AGENT.md](../default_workspace/agents/cookie/AGENT.md)

## Запуск

```bash
cd 17-memory
uv run my-bot chat

# You: Remember that I my name is Zane
# Pickle: Got it! I've saved that preference.

uv run my-bot chat

# User: What's my name?
# Pickle: Based on your memory, you name is Zane! Hi Zane! 😸
```

## Заметка

Здесь используется подход **специализированного агента**. Альтернативы:

| Подход | Описание |
|----------|-------------|
| **Специализированный агент** (здесь) | Отдельный memory-агент через dispatch |
| **Прямые инструменты** | Инструменты памяти у основного агента |
| **Через навыки** | CLI вроде grep |
| **Векторная БД** | семантический поиск по эмбеддингам |

### Каталог памяти (pickle-bot)

```
memories/
├── topics/
│   ├── preferences.md    # Предпочтения
│   └── identity.md       # Кто пользователь
├── projects/
│   └── my-project.md     # Заметки по проекту
└── daily-notes/
    └── 2024-01-15.md     # Дневник
```

## Дальше

Деплой, расширение и кастомизация под себя.
