# hh-apply-suite

> MCP-сервер для отклика на вакансии hh.ru: парсинг вакансии → ресёрч GitHub → адаптация сопровода → отправка.

[![MIT License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org)
[![MCP](https://img.shields.io/badge/MCP-compatible-purple.svg)](https://modelcontextprotocol.io)

## 🎯 Что это

MCP-сервер с 5 инструментами для отклика на hh.ru:

- 🔍 **parse_vacancy** — парсинг вакансии с hh.ru (API + HTML fallback)
- 👤 **research_github** — ресёрч GitHub кандидата (топ-репо, стек, метрики)
- ✍️ **write_cover** — генерация сопровода (150-220 слов, ATS-friendly)
- 💬 **answer_hr** — ответы на 12 типовых вопросов HR
- ✅ **ats_check** — проверка ATS-совместимости

## 📦 Установка

```bash
git clone https://github.com/shekelstrong/hh-apply-suite.git
cd hh-apply-suite
pip install -r requirements.txt
```

Опционально: `GITHUB_TOKEN` для повышения rate-limit (5000 vs 60 req/h).

## 🛠 MCP Tools

### parse_vacancy
```python
result = await parse_vacancy.run("https://hh.ru/vacancy/123456")
# → {title, company, salary, description, requirements, ats_keywords, ...}
```

### research_github
```python
result = await research_github.run("shekelstrong", keywords=["python", "telegram", "ai"])
# → {profile, top_repos (10), stacks, total_repos}
```

### write_cover
```python
result = await write_cover.run(
    vacancy=parse_result,
    github_profile=github_result,
    candidate={"name": "Василий", "years": 3}
)
# → {cover_letter, length_words, role_detected, structure}
```

### answer_hr
12 категорий вопросов: full_time, schedule, niche_comfort, relocate, reason_leaving, salary, experience, start_date, why_us, self_employed, tech_stack, ai_experience.

```python
result = await answer_hr.run("Готовы на полный день?")
# → "Да, готов на полный день с полным фокусом..."
```

### ats_check
```python
result = await ats_check.run(cover_text, vacancy)
# → {ok, score (0-1), issues, suggestions}
```

## 📁 Структура

```
hh-apply-suite/
├── README.md
├── LICENSE (MIT)
├── SKILL.md
├── requirements.txt
├── src_mcp/
│   ├── server.py
│   └── tools/
│       ├── parse_vacancy.py
│       ├── research_github.py
│       ├── write_cover.py
│       ├── answer_hr.py
│       └── ats_check.py
└── .github/workflows/ci.yml
```

## 🎨 Стиль сопровода (правила)

- 150-220 слов (НЕ больше)
- ОДИН вариант, не два
- 4-5 буллетов, каждый с метрикой
- ATS-ключевики из вакансии
- Без воды: "большой опыт", "стремлюсь", "готов приносить пользу"
- Подпись строго 3 строки

## 📄 License

MIT © Vasiliy Nedopekin (shekelstrong)
