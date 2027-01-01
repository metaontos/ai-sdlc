---
description: Основные правила AI-SDLC для задач в проекте {{PROJECT_NAME}}
globs:
alwaysApply: true
---

# Project Rules (AI-SDLC)

## Source of truth hierarchy

1. `.archcore/` — канонические спецификации, ADR, правила и планы для **новых** изменений.
   Чтение и запись — только через MCP-инструменты Archcore (`init_project`, `list_documents`,
   `get_document`, `search_documents`, `create_document`, `update_document`, `remove_document`,
   `add_relation`, `remove_relation`, `list_relations`, `install_host_config`).
   Ограниченные исключения для raw read-only: заданная спека у Goldfish-персоны
   и файловый `sdd_audit.py` (Markdown в выбранных корнях). Они ничего не пишут;
   любые изменения `.archcore/` остаются только через MCP.
2. `{{DOC_ROOT}}` — каноническая документация проекта (locus). Правь как есть;
   **не дублируй** требования между `.archcore/` и ней.
3. Корневой файл инструкций (`AGENTS.md`/`CLAUDE.md`/`GEMINI.md`) и локальные
   правила — инженерные правила репозитория.
4. `README.md` — команды запуска и проверки.
5. Существующие тесты и публичные контракты.
6. `graphify-out/graph.json` (Graphify MCP или CLI) — структурная карта кода, если собран.

Если документы противоречат коду — не разрешай противоречие самостоятельно:
опиши его и запроси решение пользователя.

## Канонический пакет спецификации

- Новая работа оформляется как **пакет** взаимосвязанных артефактов, а не один файл:
  `{{NEUTRAL_ROOT}}/spec-package/` (`README.md` — состав и жизненный цикл, `SPEC.tmpl.md`).
- Статус идёт по шкале **draft → review → approved → implemented → verified → superseded**
  (отклонение — `rejected`). Грубая шкала инструмента — `draft`/`accepted`/`rejected`
  (поле `status:` в шапке); точный шаг фиксируется полем `lifecycle:` в секции `# Meta`
  тела документа, так как Archcore MCP сохраняет из шапки только `title`/`status`.
- Девять стадий, включая стадию **convergence** (сведение кода и спеки) — обязательна
  перед review/merge.

## Трассируемость

- Связи между артефактами **типизированы** (`satisfies`, `refines`, `implements`,
  `verifies`, `derives-from`, `depends-on`, `mitigates`, `supersedes`);
  словарь и матрица — `{{NEUTRAL_ROOT}}/spec-package/traceability.md`.
- Перед изменением требования — impact analysis по графу (blast radius).
- Orphan-детект (read-only): `python3 {{NEUTRAL_ROOT}}/tools/sdd_audit.py --repo . --trace`.
  Авто-корни включают `doc_root` из `{{NEUTRAL_ROOT}}/manifest.json`; для каталога вне
  авто-детекта добавь `--docs-root <путь>` (можно несколько).

## Evidence-based completion

- Завершение стадии подтверждается **evidence bundle**, а не утверждением агента:
  `{{NEUTRAL_ROOT}}/spec-package/evidence-bundle.md`.
- Автор изменения не признаёт своё доказательство достаточным (проверка проверяющего).

## Routing документов

- `design`/`plan` пишут спецификацию и план через Archcore MCP (`create_document`) в `.archcore/`.
  **Не** использовать `docs/staging/specs/` и `docs/staging/plans/`.
- `archive`/`ship` **не удаляют** `.archcore/`; актуализируют через `update_document`
  (статус `accepted` — после подтверждения пользователя).
- Прямой file-write в `.archcore/*.md` запрещён.

## Mandatory workflow

- Перед задачей, меняющей код, загрузи triage-процедуру адаптера хоста (`{{TRIAGE_SKILL}}`)
  и следуй ей; при значении `none` используй встроенную процедуру — шаги этого раздела.
- Объяви одной строкой: `scope=<trivial|small|standard|complex|debug|vague|onboard>, loading=<skills>`
  (добавь `topology=multi-module`, если изменение затрагивает несколько модулей/репозиториев).
- Собери контекст под scope **одним вызовом** `python3 {{NEUTRAL_ROOT}}/tools/context-pack.py`
  и объяви: `context: scope=<x>, sources=[...], graph=on|off`
  (правила — `{{NEUTRAL_ROOT}}/context/compilation.md`).
- Для `standard`/`complex`: design → Goldfish-ревью спеки (skill `egm-review`) →
  утверждение спецификации → plan → утверждение плана → tdd/debug → **convergence** →
  review → ship. Не меняй код до утверждения плана.
- Goldfish-ревью — обязательный design gate: рой read-only субагентов-персон даёт findings
  в `.archcore/`; `BLOCK` закрываются до утверждения спеки. Полные gate-сценарии — в
  `sdlc-gates.md`.
- Для `trivial`/`small`: сразу к tdd.

## Approval gates

- Никогда не выполняй `commit`, `push`, `merge`, PR или deploy без явного разрешения пользователя.
- Любые изменения `.archcore/` — только через MCP.
- Для write-инструментов (production, БД, deployment, платежи, права) — только с явного разрешения.

## Контракты ролей

- Полномочия и запреты ролей (оркестратор, дизайнер, реализатор, ревьюер, персона) —
  `{{NEUTRAL_ROOT}}/contracts/README.md`. Роль не выходит за свои полномочия.

## Secrets и безопасность

- Никогда не читай `.env` и файлы с секретами; не передавай секреты в промпты.
- MCP-конфигурация не содержит секретов — только environment variables.
- Перед merge — security/privacy/licensing gate:
  `{{NEUTRAL_ROOT}}/spec-package/security-checklist.md`.

## Проверки по стеку

Команды test / lint / build / typecheck для конкретного стека — в playbooks:
`{{NEUTRAL_ROOT}}/playbooks/` (начни с `README.md` там же).

Для web-задач целевой Baseline и канал guidance — в `{{NEUTRAL_ROOT}}/playbooks/web.md`:

- Целевой Baseline проекта — `{{BASELINE_TARGET}}`; рекомендации — из Modern Web Guidance
  (`https://developer.chrome.com/docs/modern-web-guidance`).
- Advisory-скан legacy-практик (read-only, не блокирует сборку):
  `python3 {{NEUTRAL_ROOT}}/tools/web-legacy-scan.py --repo .`.
