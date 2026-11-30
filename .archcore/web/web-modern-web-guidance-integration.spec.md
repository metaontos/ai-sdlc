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

## R-001

Kit MUST направлять web-задачи через playbook `web.md`.

## R-002

WHEN web-задача запрашивает guidance, kit MUST передавать запрос каноническому источнику MWG.

## R-003

Kit MUST резолвить токен `{{BASELINE_TARGET}}` в целевой Baseline проекта.

## R-004

WHEN `{{BASELINE_TARGET}}` не задан, kit MUST применять Baseline по умолчанию текущего набора MWG.

## R-005

Kit MUST поставлять advisory-инструмент `web-legacy-scan` со списком legacy-признаков.

## R-006

Kit SHOULD привязывать целевой Baseline к корневому файлу инструкций для контекста агентов.

## R-007

Kit MAY добавлять опциональное правило web-платформы поверх playbook.

# Constraints & Invariants

- Q-001: kit MUST NOT дублировать каталог MWG — знание остаётся в каноническом источнике.
- Q-002: `web-legacy-scan` является advisory — он сообщает о legacy-практиках и MUST NOT блокировать сборку.
- Q-003: подстановка `{{BASELINE_TARGET}}` MUST принимать только значения из конфигурации проекта.
- Q-004: Invariant — каждый guidance-ответ kit MUST указывать Baseline, к которому он относится.

# Failure Behavior

## R-008

IF канонический источник MWG недоступен, THEN kit MUST вернуть ошибку с указанием источника.

## R-009

IF `{{BASELINE_TARGET}}` содержит неизвестное значение, THEN kit MUST отклонить подстановку и перечислить допустимые значения.

## R-010

WHEN advisory `web-legacy-scan` не может прочитать артефакт, kit MUST помечать результат как inconclusive и продолжать.

# Conformance

Реализация конформна, когда выполняются все MUST-требования, инварианты и правила отказа выше. Каждый guidance-ответ адресует ровно один разрешённый Baseline.

```txt
Given проект с заданным {{BASELINE_TARGET}}
When агент выполняет web-задачу через web.md
Then guidance соответствует целевому Baseline, а legacy-scan даёт только advisory
```

# Trace links

Решения kit (в том числе D-k31) ведутся в `DECISIONS.md` вне `.archcore/`, поэтому
они не являются узлами этого файлового графа и указываются как текст (`@DECISIONS.md`),
а не ребром TRACE.

- `template/playbooks/web.md` implements SPEC-MWG-001
- `template/tools/web-legacy-scan.py` implements SPEC-MWG-001
- `tests/test_round8_audit.py` verifies SPEC-MWG-001
- `template/playbooks/web.md` implements R-001
- `tests/test_round8_audit.py` verifies R-001
- `template/playbooks/web.md` implements R-002
- `tests/test_round18_audit.py` verifies R-002
- `template/playbooks/web.md` implements R-003
- `tests/test_round8_audit.py` verifies R-003
- `template/playbooks/web.md` implements R-004
- `tests/test_round8_audit.py` verifies R-004
- `template/tools/web-legacy-scan.py` implements R-005
- `tests/test_round8_audit.py` verifies R-005
- `template/agents-sdlc-block.md` implements R-006
- `tests/test_round8_audit.py` verifies R-006
- `template/playbooks/web.md` implements R-007
- `tests/test_round18_audit.py` verifies R-007
- `template/playbooks/web.md` implements R-008
- `tests/test_round18_audit.py` verifies R-008
- `template/playbooks/web.md` implements R-009
- `tests/test_round8_audit.py` verifies R-009
- `template/tools/web-legacy-scan.py` implements R-010
- `tests/test_round8_audit.py` verifies R-010
- `template/playbooks/web.md` implements Q-001
- `tests/test_round18_audit.py` verifies Q-001
- `template/tools/web-legacy-scan.py` implements Q-002
- `tests/test_round8_audit.py` verifies Q-002
- `template/playbooks/web.md` implements Q-003
- `tests/test_round8_audit.py` verifies Q-003
- `template/playbooks/web.md` implements Q-004
- `tests/test_round18_audit.py` verifies Q-004
