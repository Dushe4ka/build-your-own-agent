# Шаг 01: дать агенту инструмент

> Простые инструменты сильнее, чем кажется. Read, Write, Bash — уже многое.

## Подготовка

Как в шаге 00 — скопируйте конфиг и добавьте ключ API:

```bash
cp default_workspace/config.example.yaml default_workspace/config.user.yaml
# Отредактируйте config.user.yaml и укажите API-ключ
```

## Что собираем

Переход от «только болтает» к реальным действиям в окружении.

<img src="01-tools.svg" align="center" width="100%" />

## Ключевые части

- **Stop Reason**: цикл останавливается по `end_turn` или из-за `tool_use`
- **Tools**: реестр инструментов и выполнение вызовов
- **Tool Calling Loop**: агент вызывает инструменты, результаты попадают в историю, диалог продолжается



[src/mybot/tools/base.py](src/mybot/tools/base.py)

```python
class BaseTool(ABC):
    name: str
    description: str
    parameters: dict[str, Any]

    @abstractmethod
    async def execute(self, session: "AgentSession", **kwargs: Any) -> str:
        pass

    def get_tool_schema(self) -> dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters,
            },
        }
```

[src/mybot/core/agent.py](src/mybot/core/agent.py)

Интеграция инструментов в чат-цикл.

```python
class AgentSession:
    async def chat(self, message: str) -> str:
        user_msg: Message = {"role": "user", "content": message}
        self.state.add_message(user_msg)

        tool_schemas = self.tools.get_tool_schemas()

        while True:
            messages = self.state.build_messages()
            content, tool_calls = await self.agent.llm.chat(messages, tool_schemas)

            assistant_msg: Message = {
                "role": "assistant",
                "content": content,
                "tool_calls": [...],
            }
            self.state.add_message(assistant_msg)

            if not tool_calls:
                break

            await self._handle_tool_calls(tool_calls)

        return content
```


## Запуск

```bash
cd 01-tools
uv run my-bot chat

# You: Hey Can you read your README.md please?
# pickle: I found and read the README.md file! 🐱

# # Step 01: Tools - Read, Write, Bash is Powerful Enough

# Give the agent the ability to execute tools (read, write, edit, bash) and interact with the filesystem.
# [More lines]
```

## Дальше

[Шаг 02: навыки](../02-skills/) — динамическая подгрузка возможностей через SKILL.md
