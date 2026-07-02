"""HH Apply Suite MCP Server."""

import asyncio
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from src_mcp.tools import parse_vacancy, research_github, write_cover, answer_hr, ats_check


app = Server("hh-apply-suite")


@app.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="parse_vacancy",
            description="Парсинг вакансии с hh.ru: title, company, salary, description, требования, ATS-ключевые слова.",
            inputSchema={
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "URL вакансии на hh.ru"},
                },
                "required": ["url"],
            },
        ),
        Tool(
            name="research_github",
            description="Ресёрч GitHub кандидата: топ-релевантные репо, стек, метрики (звёзды, форки), активность.",
            inputSchema={
                "type": "object",
                "properties": {
                    "username": {"type": "string", "description": "GitHub username"},
                    "keywords": {"type": "array", "items": {"type": "string"}, "description": "Ключевые слова ниши"},
                    "max_repos": {"type": "integer", "default": 10},
                },
                "required": ["username"],
            },
        ),
        Tool(
            name="write_cover",
            description="Генерация сопроводительного письма. Стиль: 150-220 слов, без воды, 4-5 буллетов, метрики, ATS-ключевики.",
            inputSchema={
                "type": "object",
                "properties": {
                    "vacancy": {"type": "object", "description": "Результат parse_vacancy"},
                    "github_profile": {"type": "object", "description": "Результат research_github"},
                    "candidate": {"type": "object", "description": "Имя, опыт, стек, формат работы"},
                },
                "required": ["vacancy"],
            },
        ),
        Tool(
            name="answer_hr",
            description="Ответы на типовые вопросы HR: график, формат, причины ухода, переезд, командировки, ожидания по ЗП.",
            inputSchema={
                "type": "object",
                "properties": {
                    "question": {"type": "string"},
                    "context": {"type": "object", "description": "Вакансия + кандидат"},
                },
                "required": ["question"],
            },
        ),
        Tool(
            name="ats_check",
            description="Проверка сопровода: ATS-ключевые слова из вакансии, метрики, длина, буллеты, отсутствие воды.",
            inputSchema={
                "type": "object",
                "properties": {
                    "cover_text": {"type": "string"},
                    "vacancy": {"type": "object"},
                },
                "required": ["cover_text", "vacancy"],
            },
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    import json
    try:
        if name == "parse_vacancy":
            result = await parse_vacancy.run(**arguments)
        elif name == "research_github":
            result = await research_github.run(**arguments)
        elif name == "write_cover":
            result = await write_cover.run(**arguments)
        elif name == "answer_hr":
            result = await answer_hr.run(**arguments)
        elif name == "ats_check":
            result = await ats_check.run(**arguments)
        else:
            return [TextContent(type="text", text=f"Unknown tool: {name}")]
        return [TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))]
    except Exception as e:
        return [TextContent(type="text", text=f"Error: {type(e).__name__}: {e}")]


async def main():
    async with stdio_server() as (rs, ws):
        await app.run(rs, ws, app.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
