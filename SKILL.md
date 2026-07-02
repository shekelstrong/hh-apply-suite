---
name: hh-apply-suite
description: Отклик на вакансии hh.ru. Парсинг вакансии, ресёрч GitHub, сопровод (150-220 слов, ATS-friendly), ответы на 12 типовых вопросов HR.
---

# HH Apply Suite

MCP-сервер для отклика на вакансии hh.ru. Используй когда юзер скидывает вакансию и просит написать сопровод, откликнуться, или подготовить отклик.

## Когда использовать

- Юзер скидывает URL вакансии hh.ru и говорит «напиши сопровод», «откликнись», «подготовь отклик»
- Юзер скидывает текст вакансии и просит сопровод
- HR присылает вопросы (график, формат, причины ухода, опыт) — нужны готовые ответы
- Нужно проверить черновик сопровода на ATS

## 5 tools pipeline

```
URL → parse_vacancy → research_github → write_cover → ats_check → отправка
                              ↓
                         answer_hr (если HR-вопросы отдельно)
```

## Алгоритм

### 1. Парсинг вакансии (`parse_vacancy`)

- Пробует публичное API `https://api.hh.ru/vacancies/<id>`
- Если API заблокирован — fallback на HTML парсинг
- Возвращает: title, company, salary, description, requirements, ats_keywords

### 2. Ресёрч GitHub (`research_github`)

- Сортирует репо по релевантности (звёзды + совпадение keywords)
- Возвращает: top-10 репо, стек по языкам, метрики профиля

### 3. Сопровод (`write_cover`)

- Авто-детект роли по title/description (frontend/backend/ai/pm/fullstack)
- Шаблон под каждую роль
- ATS-ключевики из вакансии
- Стиль: 150-220 слов, 4-5 буллетов с метриками, без воды

### 4. ATS-проверка (`ats_check`)

- Длина (130-250 слов)
- ATS-ключевики (≥30% найдено)
- Запрещённые фразы (большой опыт / стремлюсь / увлеченный / ...)
- Метрики в буллетах
- Подпись (Telegram + GitHub)

### 5. HR-вопросы (`answer_hr`)

12 категорий: full_time, schedule, niche_comfort, relocate, business_trip, reason_leaving, salary, experience, start_date, why_us, self_employed, tech_stack, ai_experience.

Если вопрос не распознан — generic fallback.

## Pitfalls

| Ошибка | Последствие | Как избежать |
|---|---|---|
| Сопровод 400+ слов | HR не читает | `ats_check` перед отправкой |
| Вода: "стремлюсь" | HR фильтрует | Чек-лист в `ats_check` |
| Без метрик | "один из" | Каждый буллет = цифра |
| Два варианта | Юзер паникует | ОДИН, без выбора |
| Имена проектов в тексте | "реклама себя" | Только обобщения + GitHub |
| Подпись "@nedopekin" | Не кликабельно | `https://t.me/nedopekin` |
| GitHub упомянут >1 раза | Избыточно | 1 раз в шапке |
| ATS-ключевики 0% | Провал фильтра | `parse_vacancy.ats_keywords` → в сопровод |

## Источники

4 скилла из Hermes: vacancy-response-writing, cover-letter-tech-vacancy, hh-vacancy-cover-letter, repo-honesty-audit.

Голос Недошекина: 3+ года end-to-end, 60+ репо, продакт-инженер.
