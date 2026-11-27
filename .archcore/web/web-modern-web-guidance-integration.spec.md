---
title: "Интеграция Modern Web Guidance в контур AI-SDLC для web-разработки"
status: accepted
tags:
  - "baseline"
  - "guidance"
  - "kit"
  - "mwg"
  - "web"
---

# Meta

id: SPEC-MWG-001
lifecycle: approved
owner: kit maintainers
created: 2026-11-11
locus: .archcore/web

# Purpose & Scope

Эта спецификация нормативна для интеграции Modern Web Guidance (MWG) в контур `ai-sdlc` для web-разработки: web-playbook, канал guidance, advisory-инструмент и привязка целевого Baseline.

Depended on by: агенты, выполняющие web-задачи; playbook `web.md`; advisory-инструмент `web-legacy-scan`; привязка Baseline в корневом файле инструкций (`AGENTS.md`/`CLAUDE.md`/`GEMINI.md`).

Опирается на решения kit: @DECISIONS.md — D-k22 (образец read-only инструмента), D-k25 (read-only исключения аудитора), D-k28/D-k30 (контракт токенов и чистое чтение), D-k31 (эта интеграция).

Out of scope: реализация и каталог самих MWG-рекомендаций (канонический источник — `https://developer.chrome.com/docs/modern-web-guidance`); правила профилей, не относящихся к web.

# Surface

- Playbook web-профиля: @web.md — точка входа kit для web-задач; потребляется агентами и правилами профиля.
- Токен целевого Baseline: `{{BASELINE_TARGET}}` — параметр подстановки, значение задаёт потребитель проекта.
- Канал guidance `web-guidance`: passthrough-ссылка на канонический источник MWG (часть web-playbook).
- Advisory-инструмент `web-legacy-scan`: read-only, вход — артефакты web-кода, выход — список найденных legacy-практик (по образцу `tools/sdd_audit.py`).
- Опциональное правило web-платформы: использует web-команды kit и опирается на Baseline-привязку.

# Normative Behavior

1. Kit MUST направлять web-задачи через playbook `web.md`.
2. WHEN web-задача запрашивает guidance, kit MUST передавать запрос каноническому источнику MWG.
3. Kit MUST резолвить токен `{{BASELINE_TARGET}}` в целевой Baseline проекта.
4. WHEN `{{BASELINE_TARGET}}` не задан, kit MUST применять Baseline по умолчанию текущего набора MWG.
5. Kit MUST поставлять advisory-инструмент `web-legacy-scan` со списком legacy-признаков.
6. Kit SHOULD привязывать целевой Baseline к корневому файлу инструкций для контекста агентов.
7. Kit MAY добавлять опциональное правило web-платформы поверх playbook.

# Constraints & Invariants

- Constraint: kit MUST NOT дублировать каталог MWG — знание остаётся в каноническом источнике.
- Constraint: `web-legacy-scan` является advisory — он сообщает о legacy-практиках и MUST NOT блокировать сборку.
- Constraint: подстановка `{{BASELINE_TARGET}}` MUST принимать только значения из конфигурации проекта.
- Invariant: каждый guidance-ответ kit MUST указывать Baseline, к которому он относится.

# Failure Behavior

1. IF канонический источник MWG недоступен, THEN kit MUST вернуть ошибку с указанием источника.
2. IF `{{BASELINE_TARGET}}` содержит неизвестное значение, THEN kit MUST отклонить подстановку и перечислить допустимые значения.
3. WHEN advisory `web-legacy-scan` не может прочитать артефакт, kit MUST помечать результат как inconclusive и продолжать.

# Conformance

Реализация конформна, когда выполняются все MUST-требования, инварианты и правила отказа выше. Каждый guidance-ответ адресует ровно один разрешённый Baseline.

```txt
Given проект с заданным {{BASELINE_TARGET}}
When агент выполняет web-задачу через web.md
Then guidance соответствует целевому Baseline, а legacy-scan даёт только advisory
```

# Trace links

- `template/playbooks/web.md` implements SPEC-MWG-001
- `template/tools/web-legacy-scan.py` implements SPEC-MWG-001
- `tests/test_round8_audit.py` verifies SPEC-MWG-001
- ADR-D-k31 refines SPEC-MWG-001
