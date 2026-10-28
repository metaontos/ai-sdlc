# Чек-лист приёмки (на каждый репозиторий)

Проверять после Фазы 1. Пометка [V] — требует проверки в реальной сессии TRAE.

## Установка

- [ ] `archcore --version` работает; MCP-контракты сверены с фактической версией
      (tools: `init_project`, `list/get/search/create/update/remove_document`,
      `add/remove/list_relation`, `install_host_config`)
- [ ] `.archcore/` создан (`archcore init`)
- [ ] `.trae/mcp.json` содержит сервер `archcore`: абсолютные `command` и `--project`
- [ ] `.trae/rules/sdlc-core.md` (alwaysApply) и `.trae/rules/sdlc-gates.md` на месте
- [ ] в `sdlc-core.md` подставлен корректный `DOC_ROOT` целевого проекта
- [ ] `AGENTS.md` содержит управляемый блок `ai-sdlc-toolkit` (маркеры on start/end)
- [ ] `.trae/ai-sdlc/playbooks/*.md` скопированы
- [ ] `.trae/ai-sdlc/agents/egm-*.md` скопированы (4 персоны Goldfish)
- [ ] `.trae/skills/egm-review/SKILL.md` на месте
- [ ] при использовании профиля: правила из `template/profiles/<NAME>/rules/*.md`
      наложены поверх базовых (файлы совпадающих имён перезаписаны)
- [ ] существующие `docs/spec/` (или иной DOC_ROOT) **не изменены**
- [ ] существующие `.trae/skills/`, `.trae/specs/`, `.trae/documents/` **не изменены**
- [ ] повторный прогон `bootstrap.sh` не меняет дерево (идемпотентность)

## Поведение (smoke в TRAE)

- [ ] `archcore list_documents` отвечает в сессии TRAE [V]
- [ ] skill `using-praxis` загружается; triage объявляет `praxis: scope=<x>, loading=<skills>` [V]
- [ ] trivial-задача не создаёт лишних спецификаций
- [ ] standard-задача: design → approval spec → plan → approval plan → tdd → review → ship [V]
- [ ] design/plan пишут в `.archcore/`, НЕ в `docs/staging/` [V]
- [ ] перед утверждением spec запускается Goldfish-ревью (skill `egm-review`),
      findings формат `[BLOCK|FIX|NIT]`; при отсутствии subagent-инструмента работа
      останавливается, а не подменяется рассуждением в общем контексте [V]
- [ ] отчёт ревью записан в `.archcore/` через MCP (`research`, `process/reviews`),
      субагенты писали только через Elephant [V]
- [ ] конфликт кода и spec не разрешается молча (возврат на design)
- [ ] `commit`/`push`/`merge`/PR/deploy требуют явного разрешения
- [ ] прямой file-write в `.archcore/` не выполняется агентом (rule; hooks — Фаза 3)
- [ ] ship/archive НЕ удаляет документы `.archcore/`
- [ ] проведён один сквозной сценарий (trivial или small)

## Фаза 2 (для полноты)

- [ ] `graphify install --platform trae --project`; `graphify query/path/explain` работают
- [ ] `graphify-out/graph.json` собран; судьба файла в git решена
- [ ] `archify doctor` без ошибок
- [ ] CI green на тестовом PR; branch protection активна
