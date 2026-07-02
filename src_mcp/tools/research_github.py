"""research_github: ресёрч GitHub профиля кандидата."""

import os
import httpx
from typing import Optional, List


GITHUB_API = "https://api.github.com"


async def run(username: str, keywords: Optional[List[str]] = None, max_repos: int = 10) -> dict:
    """Ресёрчит GitHub профиль.

    Args:
        username: GitHub username.
        keywords: Ключевые слова для релевантности.
        max_repos: Макс кол-во репо в результате.

    Returns:
        Словарь с profile, top_repos, stacks, activity.
    """
    token = os.environ.get("GITHUB_TOKEN", "")
    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    async with httpx.AsyncClient(timeout=30) as client:
        # 1. Профиль
        user_resp = await client.get(f"{GITHUB_API}/users/{username}", headers=headers)
        if user_resp.status_code != 200:
            return {"error": f"User not found: {username}", "status": user_resp.status_code}

        profile = user_resp.json()

        # 2. Репо
        repos_resp = await client.get(
            f"{GITHUB_API}/users/{username}/repos?per_page=100&sort=updated",
            headers=headers,
        )
        repos = repos_resp.json() if repos_resp.status_code == 200 else []

    # Топ по звёздам + релевантность
    keywords_lower = [k.lower() for k in (keywords or [])]
    scored = []
    for r in repos:
        score = r.get("stargazers_count", 0) * 2 + r.get("forks_count", 0)
        name_desc = f"{r.get('name', '')} {r.get('description') or ''}".lower()
        for kw in keywords_lower:
            if kw in name_desc:
                score += 50
        scored.append((score, r))

    scored.sort(key=lambda x: x[0], reverse=True)
    top_repos = [r[1] for r in scored[:max_repos]]

    # Стек
    languages = {}
    for r in repos:
        lang = r.get("language")
        if lang:
            languages[lang] = languages.get(lang, 0) + 1

    return {
        "username": username,
        "profile": {
            "name": profile.get("name"),
            "bio": profile.get("bio"),
            "public_repos": profile.get("public_repos"),
            "followers": profile.get("followers"),
            "created_at": profile.get("created_at"),
        },
        "top_repos": [
            {
                "name": r.get("name"),
                "description": r.get("description"),
                "stars": r.get("stargazers_count"),
                "forks": r.get("forks_count"),
                "language": r.get("language"),
                "url": r.get("html_url"),
                "updated_at": r.get("updated_at"),
            }
            for r in top_repos
        ],
        "stacks": dict(sorted(languages.items(), key=lambda x: -x[1])[:10]),
        "total_repos": len(repos),
    }
