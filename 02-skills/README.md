# Шаг 02: навыки (Skills)

> Расширяйте агента через `SKILL.md`.

Навыки подгружаются лениво; см. [официальную документацию](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview).

## Подготовка

Как в шаге 00:

```bash
cp default_workspace/config.example.yaml default_workspace/config.user.yaml
# Отредактируйте config.user.yaml и укажите API-ключ
```

## Что собираем

Навыки — это возможности, подключаемые в рантайме. Это не изобретение OpenClaw, а открытый подход. Подробнее — в [документации](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview).

<img src="02-skills.svg" align="center" width="100%" />

## Ключевые части

- **SkillDef**: описание навыка (id, name, description, content)
- **SKILL.md**: YAML frontmatter + тело в Markdown
- **skill tool**: динамический инструмент — список навыков и загрузка содержимого по запросу



[src/mybot/tools/skill_tool.py](src/mybot/tools/skill_tool.py)

```python
def create_skill_tool(skill_loader: "SkillLoader"):
    """Factory function to create skill tool with dynamic schema."""
    skill_metadata = skill_loader.discover_skills()

    # Build XML description of available skills
    skills_xml = "<skills>\n"
    for meta in skill_metadata:
        skills_xml += f'  <skill name="{meta.name}">{meta.description}</skill>\n'
    skills_xml += "</skills>"

    @tool(name="skill", description=f"Load skill. {skills_xml}", ...)
    async def skill_tool(skill_name: str, session: "AgentSession") -> str:
        skill_def = skill_loader.load_skill(skill_name)
        return skill_def.content

    return skill_tool
```

## Заметки

В OpenClaw навыки не обязательно оформлены отдельным инструментом: часто используется **инъекция в системный промпт и чтение файлов**.

### Два подхода к навыкам

**Через инструмент (этот туториал):**
- Отдельный инструмент `skill` перечисляет навыки и подгружает контент
- Метаданные навыков попадают в описание схемы инструмента
- Агент вызывает `skill`, чтобы получить текст навыка
- Обнаружение и загрузка самодостаточны

**Через системный промпт (OpenClaw):**
- Метаданные (id, name, description) в системном промпте
- Агент читает SKILL.md обычным инструментом `read`
- Отдельный skill-tool не нужен
- Проще реестр инструментов

> Чтобы встроить навыки в системный промпт, добавьте ещё один слой промпта, как в [шаге 13: многослойные промпты](../13-multi-layer-prompts/).

## Запуск

```bash
cd 02-skills
uv run my-bot chat

# You: What skills do you have available?
# pickle: Hi there! 🐱 I have access to two specialized skills:
#
# - **cron-ops**: Create, list, and delete scheduled cron jobs
# - **skill-creator**: Guide for creating effective skills
#
# Is there something specific you'd like to do with either of these, or do you have another task I can help you with?
#
# You: Create a skill to access Weather Information
# pickle: [Loads and create a weather-info skill]
```

## Дальше

[Шаг 03: персистентность](../03-persistence/) — помнить диалоги между запусками
