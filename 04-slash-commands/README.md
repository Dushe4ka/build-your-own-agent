# Шаг 04: слэш-команды

> Прямое управление сессией из чата.

## Подготовка

Как в шаге 00:

```bash
cp default_workspace/config.example.yaml default_workspace/config.user.yaml
# Отредактируйте config.user.yaml и укажите API-ключ
```

## Что собираем

Детерминированные команды вроде `/help`, `/skills`, `/session`.

### Архитектура

<img src="04-slash-commands.svg" align="center" width="100%" />

## Ключевые части

- **Command**: базовый класс слэш-команды (async `execute`)
- **CommandRegistry**: регистрация и диспетчеризация
- **Команды**: `/help`, `/skills`, `/session`



[src/mybot/core/commands/base.py](src/mybot/core/commands/base.py) — новый файл

```python
class Command(ABC):
    """Base class for slash commands."""

    name: str
    aliases: list[str] = []
    description: str = ""

    @abstractmethod
    async def execute(self, args: str, session: "AgentSession") -> str:
        """Execute the command and return response string."""
        pass
```

[src/mybot/core/commands/registry.py](src/mybot/core/commands/registry.py) — новый файл

```python
class CommandRegistry:
    def register(self, cmd: Command) -> None:
        """Register a command and its aliases."""

    async def dispatch(self, input: str, session: "AgentSession") -> str | None:
        """Parse and execute a slash command. Returns None if not a command."""
```

[src/mybot/cli/chat.py](src/mybot/cli/chat.py) — диспетчер команд

```python
 async def run(self) -> None:
        # ... Say Hello
        while True:
            # ... Get user input

            # Check for slash commands
            cmd_response = await self.session.command_registry.dispatch(
                user_input, self.session
            )
            if cmd_response is not None:
                self.console.print(cmd_response)
                continue

            # Normal chat
            response = await self.session.chat(user_input)
            self.display_agent_response(response)

```

## Заметки

Слэш-команды можно добавлять в историю сессии (в поток сообщений к LLM) или не добавлять — это проектное решение: команды — это управление, а не содержание диалога. Оба варианта допустимы.

## Запуск

```bash
cd 04-slash-commands
uv run my-bot chat

# You: /help
# **Available Commands:**
# /help, /? - Show available commands
# /skills - List all skills or show skill details
# /session - Show current session details

# You: /session
# **Session ID:** `abc123...`
# **Agent:** Pickle (pickle)
# **Created:** 2026-03-08T12:00:00
# **Messages:** 0
```

## Дальше

[Шаг 05: сжатие контекста](../05-compaction/) — длинные диалоги без обрыва
