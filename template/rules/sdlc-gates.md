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

1. **Plan gate:** до изменения более одного файла должен существовать план в `.archcore/`
   (через Archcore MCP), утверждённый пользователем.
2. **Review gate:** перед merge/PR — review через skill `praxis-review`:
   (1) код и качество (spec match, lint/format/typecheck, tests, edges, security, scope);
   (2) соответствие каноническим документам — сравнение branch против `.archcore/`
   в обе стороны: `code-wrong` (код нарушает документ) / `spec-wrong` (документ устарел);
   (3) структурная проверка (Graphify MCP/CLI, либо явный fallback grep с оговоркой в отчёте).
3. **Approval gate:** `commit`/`push`/`merge`/`deploy` — только с явного разрешения пользователя.
4. **CI gate:** merge в основную ветку — только через CI green + branch protection,
   без прямой записи в основную ветку.

## Report format (review)

`BLOCK: <must fix>` / `FIX: <should fix>` / `NIT: <optional>`.
BLOCK закрываются до merge; FIX — закрываются или явно откладываются с причиной.
