---
description: Правила AI-SDLC gates — применять при планировании изменения, review перед merge, release/deploy
globs:
alwaysApply: false
---

# SDLC Gates

## When to apply

- Просьба «спланировать изменение / сделать фичу / реализовать X».
- Просьба «провести review / проверить код» перед merge.
- Просьба «подготовить к release / сделать deploy».

## Gates

1. **Design gate:** для `standard`/`complex` до утверждения спецификации запусти Goldfish-ревью
   (skill `egm-review`) — рой read-only субагентов-персон. Отчёт об исследовании должен
   существовать в `.archcore/` (через Archcore MCP). Findings уровня `BLOCK` закрываются
   до перехода к plan gate; если инструмент субагентов недоступен — ревью не подменяется
   рассуждением в общем контексте, работа останавливается.
2. **Plan gate:** до изменения более одного файла должен существовать план в `.archcore/`
   (через Archcore MCP), утверждённый пользователем.
3. **Review gate:** перед merge/PR — review через skill `praxis-review`:
   (1) код и качество (spec match, lint/format/typecheck, tests, edges, security, scope);
   (2) соответствие каноническим документам — сравнение branch против `.archcore/`
   в обе стороны: `code-wrong` (код нарушает документ) / `spec-wrong` (документ устарел);
   (3) структурная проверка (Graphify MCP/CLI, либо явный fallback grep с оговоркой в отчёте).
4. **Approval gate:** `commit`/`push`/`merge`/`deploy` — только с явного разрешения пользователя.
5. **CI gate:** merge в основную ветку — только через CI green + branch protection,
   без прямой записи в основную ветку.

Разграничение: `egm-review` (design gate) — **пре-код**, ревью спецификации; `praxis-review`
(review gate) — **пост-код**, ревью реализации перед merge.

## Report format (review)

`BLOCK: <must fix>` / `FIX: <should fix>` / `NIT: <optional>`.
BLOCK закрываются до merge; FIX — закрываются или явно откладываются с причиной.
