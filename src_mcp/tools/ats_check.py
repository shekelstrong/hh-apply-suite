"""ats_check: проверка сопровода на ATS-совместимость."""


# Запрещённые паттерны (HR-проваливают ATS)
FORBIDDEN_PHRASES = [
    "большой опыт",
    "стремлюсь",
    "стремление",
    "увлеченный",
    "увлечённый",
    "мотивирован",
    "индивидуальный подход",
    "качественно в срок",
    "готов приносить пользу",
    "готов приносить результат",
    "готов к новым вызовам",
    "работа в команде",
    "командный игрок",
    "быстро обучаюсь",
    "стрессоустойчив",
    "ответственный",
    "пунктуальный",
    "целеустремлённый",
    "ориентирован на результат",
    "высокая мотивация",
]


async def run(cover_text: str, vacancy: dict) -> dict:
    """Проверяет сопровод на ATS и качество.

    Args:
        cover_text: Текст сопровода.
        vacancy: Результат parse_vacancy.

    Returns:
        Словарь с score, issues, suggestions.
    """
    issues = []
    suggestions = []
    score = 1.0

    # 1. Длина
    words = len(cover_text.split())
    if words < 130:
        issues.append(f"Слишком короткий: {words} слов (минимум 130)")
        score -= 0.2
    elif words > 250:
        issues.append(f"Слишком длинный: {words} слов (максимум 250)")
        score -= 0.2
    else:
        suggestions.append(f"Длина OK: {words} слов")

    # 2. ATS-ключевики
    ats_keywords = vacancy.get("ats_keywords", [])
    if ats_keywords:
        matched = [k for k in ats_keywords if k in cover_text.lower()]
        missing = [k for k in ats_keywords if k not in cover_text.lower()]
        if len(matched) / len(ats_keywords) < 0.3:
            issues.append(f"Только {len(matched)}/{len(ats_keywords)} ATS-ключевиков найдено. Добавь: {', '.join(missing[:5])}")
            score -= 0.3
        else:
            suggestions.append(f"ATS-ключевики: {len(matched)}/{len(ats_keywords)} найдено")

    # 3. Запрещённые фразы
    found_forbidden = [p for p in FORBIDDEN_PHRASES if p in cover_text.lower()]
    if found_forbidden:
        issues.append(f"Вода в тексте (HR пропускает): {', '.join(found_forbidden)}")
        score -= 0.1 * len(found_forbidden)

    # 4. Метрики
    has_metrics = any(c in cover_text for c in ["+", "%", "k", "млн", "₽", "10+", "3+", "60+"])
    if not has_metrics:
        issues.append("Нет метрик (цифры, проценты, диапазоны)")
        score -= 0.15
    else:
        suggestions.append("Метрики присутствуют")

    # 5. Буллеты
    bullets = cover_text.count("•")
    if bullets < 3:
        issues.append(f"Мало буллетов: {bullets} (минимум 3)")
        score -= 0.15
    else:
        suggestions.append(f"Буллетов: {bullets}")

    # 6. Подпись
    has_telegram = "t.me" in cover_text.lower() or "@nedopekin" in cover_text.lower()
    has_github = "github.com" in cover_text.lower() or "shekelstrong" in cover_text.lower()
    if not (has_telegram and has_github):
        issues.append("Нет полной подписи (Telegram + GitHub)")
        score -= 0.1
    else:
        suggestions.append("Подпись OK")

    return {
        "ok": len([i for i in issues if "короткий" not in i and "длинный" not in i]) == 0,
        "score": max(0, score),
        "issues": issues,
        "suggestions": suggestions,
    }
