# Чек-лист приёмки (на каждый репозиторий)

Проверять после Фазы 1. Пометка [V] — требует проверки в реальной сессии TRAE.

## Установка

- [ ] обязательные ресурсы kit (`required_groups` в `bootstrap.sh`) полны;
      отсутствие package/skill/tools/персон останавливает bootstrap до записи
- [ ] `archcore --version` работает; MCP-контракты сверены с фактической версией
      (tools: `init_project`, `list/get/search/create/update/remove_document`,
      `add/remove/list_relation`, `install_host_config`)
- [ ] `.archcore/` создан (`archcore init`)
- [ ] `.trae/mcp.json` содержит сервер `archcore`: абсолютные `command` и `--project`
- [ ] `.trae/rules/sdlc-core.md` (alwaysApply) и `.trae/rules/sdlc-gates.md` на месте
- [ ] в `sdlc-core.md` подставлен корректный `DOC_ROOT` целевого проекта
- [ ] при повторной синхронизации `--doc-root` задан **явно** значением проекта:
      авто-детект (`docs/spec → .trae/specs → docs`) при наличии `.trae/specs/`
      переписывает locus в `sdlc-core.md` / `SPEC.tmpl.md` / `AGENTS.md` (ложный дрейф)
- [ ] `AGENTS.md` содержит управляемый блок `ai-sdlc-toolkit` (маркеры on start/end)
- [ ] `.trae/ai-sdlc/playbooks/*.md` скопированы
- [ ] `.trae/ai-sdlc/agents/egm-*.md` скопированы (4 персоны Goldfish)
- [ ] `.trae/ai-sdlc/spec-package/*.md` скопированы (пакет, трассируемость, evidence,
      security, observation)
- [ ] `.trae/ai-sdlc/contracts/*.md`, `context/*.md`, `metrics/*.md` скопированы
- [ ] `.trae/ai-sdlc/tools/sdd_audit.py` на месте; `--trace`/`--metrics` запускаются
- [ ] `.trae/ai-sdlc/hosts/README.md` и `hosts.conf` на месте
- [ ] `.trae/skills/egm-review/SKILL.md` на месте
- [ ] хост выбран осознанно (`--host`); для `verify`-хостов раскладка сверена с докой хоста
- [ ] при использовании профиля: правила из `template/profiles/<NAME>/rules/*.md`
      добавлены к базовым, общие workflow/evidence/convergence инварианты сохранены
- [ ] существующие `docs/spec/` (или иной DOC_ROOT) **не изменены**
- [ ] пользовательские skills/specs/documents **не изменены**; toolkit-managed
      `<SKILLS_DIR>/egm-review/SKILL.md` обновлён из kit
- [ ] управляемые пути и бэкап не содержат симлинков; отказ не оставляет частичных записей
- [ ] управляемые файлы не имеют hardlink; маркеры AGENTS образуют ровно одну
      корректную пару, повреждённые/дублированные маркеры дают отказ до записи
- [ ] файловые назначения обычные; FIFO и специальные типы дают отказ без зависания
- [ ] `make test` и `make verify` проходят; для `verify` Archcore CLI есть в PATH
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
- [ ] пакет спецификации ведётся как единица: `SPEC`+`TRACE`, статус `lifecycle:` в шапке [V]
- [ ] перед review пройдена стадия **convergence** (сведение кода и спеки; расхождения
      `code-wrong`/`spec-wrong` закрыты) [V]
- [ ] evidence bundle на гейт существует (тесты/линт/CI-run), доказательства проверяемы [V]
- [ ] security/privacy/licensing gate пройден (секреты/PII/лицензии); секрет в диффе — `BLOCK` [V]
- [ ] `commit`/`push`/`merge`/PR/deploy требуют явного разрешения
- [ ] после выката observation loop замкнут: сигналы спеки проверены, дрейф оформлен пакетом [V]
- [ ] прямой file-write в `.archcore/` не выполняется агентом (rule; hooks — Фаза 3)
- [ ] ship/archive НЕ удаляет документы `.archcore/`
- [ ] проведён один сквозной сценарий (trivial или small)

## Фаза 2 (для полноты)

- [ ] Graphify project-установка использует `HOST_GRAPHIFY_PLATFORM` выбранного хоста;
      `graphify query/path/explain` работают
- [ ] `graphify-out/graph.json` собран; судьба файла в git решена
- [ ] `archify doctor` без ошибок
- [ ] после подключения реальных CI-проверок шаг `configuration-required` удалён,
      runner соответствует стеку; CI green на тестовом PR
- [ ] branch protection проверена на GitHub, required check совпадает с фактическим job
