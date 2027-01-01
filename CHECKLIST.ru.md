[English](CHECKLIST.md) | **Русский**

# Чек-лист приёмки (на каждый репозиторий)

Проверять после Фазы 1. Пометка [V] — требует проверки в реальной сессии хост-агента.

## Установка

- [ ] обязательные ресурсы kit (`required_groups` в `bootstrap.sh`) полны;
      отсутствие package/skill/tools/персон останавливает bootstrap до записи
- [ ] `archcore --version` работает; MCP-контракты сверены с фактической версией
      (tools: `init_project`, `list/get/search/create/update/remove_document`,
      `add/remove/list_relations`, `install_host_config`)
- [ ] `.archcore/` создан (`archcore init`)
- [ ] MCP-конфиг выбранного хоста (`<HOST_MCP_PATH>`) содержит сервер `archcore`:
      абсолютные `command` и `--project`
- [ ] `<RULES_DIR>/sdlc-core.md` и `<RULES_DIR>/sdlc-gates.md` на месте; шапка файлов
      правил соответствует формату хоста (`HOST_RULE_FRONTMATTER`)
- [ ] в `sdlc-core.md` подставлен корректный `DOC_ROOT` целевого проекта
- [ ] при повторной синхронизации `--doc-root` задан **явно** значением проекта:
      авто-детект по кандидатам адаптера хоста (`HOST_DOC_ROOT_CANDIDATES`) при наличии
      хостового каталога спек переписывает locus в `sdlc-core.md` / `SPEC.tmpl.md` /
      `<AGENTS_FILE>` (ложный дрейф)
- [ ] `<AGENTS_FILE>` содержит управляемый блок `ai-sdlc-toolkit` (маркеры on start/end)
- [ ] `<NEUTRAL_ROOT>/playbooks/*.md` скопированы (в т.ч. `web.md` — целевой Baseline MWG)
- [ ] `<NEUTRAL_ROOT>/agents/egm-*.md` скопированы (4 персоны Goldfish)
- [ ] `<NEUTRAL_ROOT>/spec-package/*.md` скопированы (пакет, трассируемость, evidence,
      security, observation)
- [ ] `<NEUTRAL_ROOT>/contracts/*.md`, `context/*.md`, `metrics/*.md` скопированы
- [ ] восемь read-only инструментов `<NEUTRAL_ROOT>/tools/*.py` на месте
      (`sdd_audit.py`, `web-legacy-scan.py`, `toolkit-drift.py`, `debt-ratchet.py`,
      `docs-lint.py`, `review-risk.py`, `skill-index.py`, `context-pack.py`);
      `sdd_audit.py --trace`/`--metrics` запускаются
- [ ] `<NEUTRAL_ROOT>/hosts/README.md`, `hosts.conf` и `manifest.json` на месте;
      `toolkit-drift.py --repo . --strict` даёт rc=0
- [ ] `<SKILLS_DIR>/egm-review/SKILL.md` на месте
- [ ] хост выбран осознанно (`--host`); для `verify`-хостов раскладка сверена с докой хоста
- [ ] при использовании профиля: правила из `template/profiles/<NAME>/rules/*.md`
      добавлены к базовым, общие workflow/evidence/convergence инварианты сохранены
- [ ] существующие `docs/spec/` (или иной DOC_ROOT) **не изменены**
- [ ] пользовательские skills/specs/documents **не изменены**; toolkit-managed
      `<SKILLS_DIR>/egm-review/SKILL.md` обновлён из kit
- [ ] управляемые пути и бэкап не содержат симлинков; отказ не оставляет частичных записей
- [ ] управляемые файлы не имеют hardlink; маркеры `<AGENTS_FILE>` образуют ровно одну
      корректную пару, повреждённые/дублированные маркеры дают отказ до записи
- [ ] файловые назначения обычные; FIFO и специальные типы дают отказ без зависания
- [ ] `make test` и `make verify` проходят; для `verify` Archcore CLI есть в PATH
- [ ] повторный прогон `bootstrap.sh` не меняет дерево (идемпотентность)

## Режим `lite` (вместо разделов выше и ниже)

- [ ] вывод `bootstrap.sh` содержит `Состав: lite`, в `manifest.json` поле `mode` равно `lite`
- [ ] `<RULES_DIR>/ai-sdlc-lite.md` на месте, `sdlc-core.md` и `sdlc-gates.md` отсутствуют
- [ ] managed-блок в `<AGENTS_FILE>` указывает на `ai-sdlc-lite.md`; особенности проекта — вне блока
- [ ] MCP-конфиг содержит сервер `archcore`; для `generic`/`pi` он подключён вручную
- [ ] `make drift REPO=<repo>` из каталога kit даёт rc=0; повторный прогон не меняет дерево
- [ ] small-задача: агент объявляет `scope=small` и не создаёт спецификацию [V]
- [ ] standard-задача: spec и plan в `draft` → согласие → `accepted` → падающий тест → код →
      таблица критериев; до согласия код не меняется [V]
- [ ] без сервера `archcore` агент останавливается до спецификации [V]

## Поведение (smoke в сессии хост-агента)

- [ ] `archcore list_documents` отвечает в сессии хост-агента [V]; сервер активирован
      хост-специфично: для `claude` — одобрен project-scope `archcore` (или
      `enableAllProjectMcpServers`), для `opencode` — остановлен фоновый сервис, для
      `gemini`/`codex` — перезапущена сессия (см. ONBOARDING, шаг 6; A16)
- [ ] triage-процедура адаптера (`HOST_TRIAGE_SKILL`; при `none` — встроенная)
      загружается; triage объявляет `scope=<x>, loading=<skills>` [V]
- [ ] контекст собирается одним вызовом `context-pack.py`; объявлена строка
      `context: scope=<x>, sources=[...], graph=on|off`
- [ ] review-процедура (`HOST_REVIEW_SKILL`; при `none` — встроенная) и
      `review-risk.py` маршрутизируют изменения перед review [V]
- [ ] trivial-задача не создаёт лишних спецификаций
- [ ] standard-задача: design → Goldfish-ревью spec → approval spec → plan → approval plan →
      tdd → convergence → review → ship [V]
- [ ] design/plan пишут в `.archcore/`, НЕ в `docs/staging/` [V]
- [ ] перед утверждением spec запускается Goldfish-ревью (skill `egm-review`),
      findings формат `[BLOCK|FIX|NIT]`; при отсутствии subagent-инструмента работа
      останавливается, а не подменяется рассуждением в общем контексте [V]
- [ ] отчёт ревью записан в `.archcore/` через MCP (`research`, `process/reviews`),
      субагенты писали только через Elephant [V]
- [ ] конфликт кода и spec не разрешается молча (возврат на design)
- [ ] пакет спецификации ведётся как единица: `SPEC`+`TRACE`, статус `lifecycle:` в секции
      `# Meta` тела (MCP сохраняет из шапки только `title`/`status`) [V]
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
