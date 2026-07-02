"""parse_vacancy: парсинг вакансии с hh.ru."""

import re
import httpx
from typing import Optional


async def run(url: str) -> dict:
    """Парсит вакансию с hh.ru.

    Args:
        url: URL вакансии (https://...hh.ru/vacancy/XXXXX).

    Returns:
        Словарь с title, company, salary, description, requirements, ats_keywords.
    """
    # Пробуем публичное API
    vacancy_id = _extract_id(url)
    if not vacancy_id:
        return {"error": f"Не удалось извлечь ID вакансии из URL: {url}"}

    api_url = f"https://api.hh.ru/vacancies/{vacancy_id}"
    headers = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36",
        "HH-User-Agent": "hh-apply-suite/1.0 (github.com/shekelstrong/hh-apply-suite)",
    }

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.get(api_url, headers=headers)

    if resp.status_code != 200:
        # Fallback: парсим HTML
        return await _parse_html(url)

    data = resp.json()

    description = data.get("description", "")
    description_clean = re.sub(r"<[^>]+>", " ", description)
    description_clean = re.sub(r"\s+", " ", description_clean).strip()

    requirements = _extract_requirements(description)
    ats_keywords = _extract_ats_keywords(description)

    return {
        "vacancy_id": vacancy_id,
        "title": data.get("name"),
        "company": data.get("employer", {}).get("name"),
        "salary": data.get("salary"),
        "area": data.get("area", {}).get("name"),
        "experience": data.get("experience", {}).get("name"),
        "employment": data.get("employment", {}).get("name"),
        "schedule": data.get("schedule", {}).get("name"),
        "description": description_clean,
        "requirements": requirements,
        "ats_keywords": ats_keywords,
        "skills": [s["name"] for s in data.get("key_skills", [])],
        "url": url,
    }


def _extract_id(url: str) -> Optional[str]:
    m = re.search(r"/vacancy/(\d+)", url)
    return m.group(1) if m else None


def _extract_requirements(description: str) -> list:
    """Извлекает требования из описания (после 'Требования:', 'Ожидаем:', 'Необходимо:')."""
    text = re.sub(r"<[^>]+>", " ", description).lower()
    markers = ["требования:", "ожидаем:", "необходимо:", "must have:", "обязательно:"]

    for marker in markers:
        if marker in text:
            idx = text.index(marker)
            chunk = text[idx:idx + 2000]
            # Простая разбивка по строкам/буллетам
            lines = re.split(r"[•\n\-]+", chunk)
            return [l.strip(" .:") for l in lines if l.strip() and len(l.strip()) > 5][:10]

    return []


def _extract_ats_keywords(description: str) -> list:
    """Извлекает ключевые слова для ATS."""
    text = re.sub(r"<[^>]+>", " ", description).lower()
    # Технологии и методологии (распространённые)
    techs = [
        "python", "javascript", "typescript", "react", "next.js", "vue", "angular",
        "node.js", "fastapi", "django", "flask", "postgresql", "mysql", "mongodb",
        "redis", "docker", "kubernetes", "aws", "gcp", "azure", "ci/cd",
        "git", "agile", "scrum", "kanban", "jira", "rest api", "graphql",
        "machine learning", "ai", "llm", "openai", "claude", "rag",
        "aiogram", "telegram", "playwright", "selenium",
    ]
    return [t for t in techs if t in text]


async def _parse_html(url: str) -> dict:
    """Fallback на случай если API не отдаёт."""
    headers = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36",
    }
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.get(url, headers=headers, follow_redirects=True)

    if resp.status_code != 200:
        return {"error": f"HTTP {resp.status_code}", "url": url}

    html = resp.text
    title_match = re.search(r'data-qa="vacancy-title"[^>]*>(.*?)</h1>', html, re.DOTALL)
    company_match = re.search(r'data-qa="vacancy-company-name"[^>]*>(.*?)</a>', html, re.DOTALL)
    desc_match = re.search(r'data-qa="vacancy-description"[^>]*>(.*?)</div>', html, re.DOTALL)

    title = re.sub(r"<[^>]+>", "", title_match.group(1)).strip() if title_match else "?"
    company = re.sub(r"<[^>]+>", "", company_match.group(1)).strip() if company_match else "?"

    description = ""
    if desc_match:
        description = re.sub(r"<[^>]+>", " ", desc_match.group(1))
        description = re.sub(r"\s+", " ", description).strip()

    return {
        "title": title,
        "company": company,
        "description": description,
        "ats_keywords": _extract_ats_keywords(description),
        "url": url,
        "note": "Частичный парсинг через HTML (API заблокирован)",
    }
