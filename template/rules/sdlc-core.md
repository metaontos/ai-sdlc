---
description: Основные правила AI-SDLC для задач TRAE в проекте {{PROJECT_NAME}}
globs:
alwaysApply: true
---

# Project Rules (AI-SDLC)

## Source of truth hierarchy

1. `.archcore/` — канонические спецификации, ADR, правила и планы для **новых** изменений.
   Чтение и запись — только через MCP-инструменты Archcore (`list_documents`, `get_document`,
   `search_documents`, `create_document`, `update_document`, `remove_document`,
   `add_relation`, `remove_relation`).
2. {{DOC_ROOT}} — каноническая документация проекта (locus). Правь как есть;
   **не дублируй** требования между `.archcore/` и ней.
3. `AGENTS.md` (корневой и локальные) — инженерные правила репозитория.
4. `README.md` — команды запуска и проверки.
5. Существующие тесты и публичные контракты.
6. `graphify-out/graph.json` (Graphify MCP или CLI) — структурная карта кода, если собран.

Если документы противоречат коду — не разрешай противоречие самостоятельно:
опиши его и запроси решение пользователя.

## Routing документов

- `design`/`plan` пишут спецификацию и план через Archcore MCP (`create_document`) в `.archcore/`.
  **Не** использовать `docs/staging/specs/` и `docs/staging/plans/`.
- `archive`/`ship` **не удаляют** `.archcore/`; актуализируют через `update_document`.
- Прямой file-write в `.archcore/*.md` запрещён.

## Mandatory workflow

- Перед задачей, меняющей код, загрузи skill `using-praxis` и следуй его triage.
- Объяви одной строкой: `praxis: scope=<trivial|small|standard|complex|debug|vague|onboard>, loading=<skills>`
  (добавь `topology=multi-module`, если изменение затрагивает несколько модулей/репозиториев).
- Для `standard`/`complex`: design → Goldfish-ревью спеки (skill `egm-review`) →
  утверждение спецификации → plan → утверждение плана → tdd/debug → review → ship.
  Не меняй код до утверждения плана.
- Goldfish-ревью — обязательный design gate: рой read-only субагентов-персон даёт findings
  в `.archcore/`; `BLOCK` закрываются до утверждения спеки. Полные gate-сценарии — в
  `sdlc-gates.md`.
- Для `trivial`/`small`: сразу к tdd.

## Approval gates

- Никогда не выполняй `commit`, `push`, `merge`, PR или deploy без явного разрешения пользователя.
- Любые изменения `.archcore/` — только через MCP.
- Для write-инструментов (production, БД, deployment) — только с явного разрешения.

## Secrets

- Никогда не читай `.env` и файлы с секретами; не передавай секреты в промпты.
- MCP-конфигурация не содержит секретов — только environment variables.

## Проверки по стеку

Команды test / lint / build / typecheck для конкретного стека — в playbooks:
`.trae/ai-sdlc/playbooks/` (начни с `README.md` там же).
