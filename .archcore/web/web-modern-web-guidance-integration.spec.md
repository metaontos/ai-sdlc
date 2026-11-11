---
title: "Интеграция Modern Web Guidance в контур AI-SDLC для web-разработки"
status: draft
tags:
  - "baseline"
  - "guidance"
  - "kit"
  - "mwg"
  - "web"
---

## Purpose & Scope

Эта спецификация нормативна для интеграции Modern Web Guidance (MWG) в контур `ai-sdlc` для web-разработки: playbook web-профиля, контракты guidance и advisory, привязка целевого Baseline.

Depended on by: агенты, выполняющие web-задачи; playbook `web.md`; advisory-проверка `legacy-scan`; привязка Baseline в `AGENTS.md`.

Out of scope: реализация и каталог самих MWG-рекомендаций (канонический источник — `https://developer.chrome.com/docs/modern-web-guidance`); правила профилей, не относящихся к web.

## Surface

- Playbook web-профиля: @web.md — точка входа kit для web-задач; потребляется агентами и правилами профиля.
- Токен целевого Baseline: `{{BASELINE_TARGET}}` — параметр подстановки, значение задаёт потребитель проекта.
- Контракт guidance: `web-guidance` — passthrough-ссылка на канонический источник MWG.
- Контракт advisory-проверки: `web-legacy-scan` — вход: артефакты web-кода; выход: список найденных legacy-практик.
- Опциональное правило web-платформы: использует web-команды kit и опирается на Baseline-привязку.

## Normative Behavior

1. Kit MUST направлять web-задачи через playbook `web.md`.
2. WHEN web-задача запрашивает guidance, kit MUST передавать запрос каноническому источнику MWG.
3. Kit MUST резолвить токен `{{BASELINE_TARGET}}` в целевой Baseline проекта.
4. WHEN `{{BASELINE_TARGET}}` не задан, kit MUST применять Baseline по умолчанию текущего набора MWG.
5. Kit MUST публиковать advisory-контракт `web-legacy-scan` со списком legacy-признаков.
6. Kit SHOULD привязывать целевой Baseline к `AGENTS.md` для контекста агентов.
7. Kit MAY добавлять опциональное правило web-платформы поверх playbook.

## Constraints & Invariants

- Constraint: kit MUST NOT дублировать каталог MWG — знание остаётся в каноническом источнике.
- Constraint: `web-legacy-scan` является advisory — он сообщает о legacy-практиках и MUST NOT блокировать сборку.
- Constraint: подстановка `{{BASELINE_TARGET}}` MUST принимать только значения из конфигурации проекта.
- Invariant: каждый guidance-ответ kit MUST указывать Baseline, к которому он относится.

## Failure Behavior

1. IF канонический источник MWG недоступен, THEN kit MUST вернуть ошибку с указанием источника.
2. IF `{{BASELINE_TARGET}}` содержит неизвестное значение, THEN kit MUST отклонить подстановку и перечислить допустимые значения.
3. WHEN advisory `web-legacy-scan` не может прочитать артефакт, kit MUST помечать результат как inconclusive и продолжать.

## Conformance

Реализация конформна, когда выполняются все MUST-требования, инварианты и правила отказа выше. Каждый guidance-ответ адресует ровно один разрешённый Baseline.

```txt
Given проект с заданным {{BASELINE_TARGET}}
When агент выполняет web-задачу через web.md
Then guidance соответствует целевому Baseline, а legacy-scan даёт только advisory
```
