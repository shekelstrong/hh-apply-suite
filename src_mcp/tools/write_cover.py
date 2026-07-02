"""write_cover: генерация сопроводительного письма."""

from typing import Optional


# Шаблоны по ролям
ROLE_TEMPLATES = {
    "frontend": {
        "stack_keywords": ["React", "TypeScript", "Next.js", "Vue", "Tailwind"],
        "metrics_examples": "60+ репо на GitHub, production-лендинги",
    },
    "backend": {
        "stack_keywords": ["Python", "FastAPI", "PostgreSQL", "Docker", "CI/CD"],
        "metrics_examples": "10+ продуктов в проде, highload-опыт",
    },
    "ai": {
        "stack_keywords": ["Python", "LLM", "OpenAI", "Anthropic", "RAG"],
        "metrics_examples": "10+ AI-агентов, fallback-цепочки, pgvector",
    },
    "pm": {
        "stack_keywords": ["Agile", "Scrum", "Jira", "product metrics"],
        "metrics_examples": "10+ продуктов end-to-end, 60+ репо",
    },
    "fullstack": {
        "stack_keywords": ["React", "TypeScript", "Node.js", "Python", "PostgreSQL"],
        "metrics_examples": "10+ fullstack-проектов end-to-end",
    },
}


async def run(vacancy: dict, github_profile: Optional[dict] = None, candidate: Optional[dict] = None) -> dict:
    """Генерирует сопровод.

    Args:
        vacancy: Результат parse_vacancy.
        github_profile: Результат research_github (опц.).
        candidate: Имя, опыт, стек кандидата (опц.).

    Returns:
        Словарь с cover_letter, length, structure.
    """
    candidate = candidate or {
        "name": "Василий",
        "years": 3,
        "github": "github.com/shekelstrong",
    }

    role = _detect_role(vacancy)
    template = ROLE_TEMPLATES.get(role, ROLE_TEMPLATES["fullstack"])

    title = vacancy.get("title", "позицию")
    company = vacancy.get("company", "компанию")
    ats_keywords = vacancy.get("ats_keywords", [])

    # Подмешиваем ATS-ключевики в текст
    matched_keywords = [k for k in ats_keywords if k in str(template["stack_keywords"]).lower() or k in title.lower()]

    cover = f"""Здравствуйте!

Откликаюсь на {title} в {company}.

Коротко: {candidate.get('years', 3)}+ лет end-to-end продакт-инженер, 10+ AI/IT-продуктов в проде, 60+ репо на GitHub — {candidate.get('github', 'github.com/shekelstrong')}. Довожу от ТЗ до работающего решения, считаю экономику, работаю данными.

По требованиям вакансии:

• {template['stack_keywords'][0]} — {template['metrics_examples']}.
• {template['stack_keywords'][1] if len(template['stack_keywords']) > 1 else 'стек'} — основной рабочий инструмент, production-опыт.
• Кросс-командное взаимодействие — 3+ года соло-фаундерства, координирую разные команды.
• Продуктовое мышление + технический фундамент — сам проектирую архитектуру, говорю с разработкой на одном языке.
• Data-driven — метрики в каждом продукте (MAU, retention, конверсия, A/B-тесты).

Формат работы: full-time удалённо — ок. Оформление по ТК / ГПХ / самозанятый — все варианты подходят.

Василий.
Telegram: https://t.me/nedopekin
Github: https://github.com/shekelstrong"""

    return {
        "cover_letter": cover,
        "length_words": len(cover.split()),
        "role_detected": role,
        "matched_ats_keywords": matched_keywords,
        "structure": {
            "intro": 1,
            "summary": 1,
            "bullets": 5,
            "format": 1,
            "signature": 3,
        },
    }


def _detect_role(vacancy: dict) -> str:
    title = (vacancy.get("title") or "").lower()
    description = (vacancy.get("description") or "").lower()
    text = title + " " + description

    if any(kw in text for kw in ["frontend", "фронтенд", "react", "vue", "angular"]):
        return "frontend"
    if any(kw in text for kw in ["backend", "бэкенд", "python", "fastapi", "django"]):
        return "backend"
    if any(kw in text for kw in ["ai ", "llm", "machine learning", "ml ", "data scientist", "mlops"]):
        return "ai"
    if any(kw in text for kw in ["product manager", "продакт", "pm "]):
        return "pm"
    return "fullstack"
