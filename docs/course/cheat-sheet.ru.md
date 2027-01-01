[English](cheat-sheet.md) | **Русский**

# Шпаргалка AI-SDLC

Одна страница: команды, токены, поля и таблицы. Источник — kit
`<PATH_TO_AI_SDLC>`; при расхождении верьте kit.

Переменные курса:

```bash
export KIT=<PATH_TO_AI_SDLC>
export SANDBOX=/tmp/ai-sdlc-sandbox
```

## Команды

```bash
# Применение контура (идемпотентно)
./bootstrap.sh --repo "$SANDBOX" --dry-run                 # предпросмотр, ничего не пишет
./bootstrap.sh --repo "$SANDBOX"                           # применить (хост trae по умолчанию)
./bootstrap.sh --repo "$SANDBOX" --host codex              # другой хост-адаптер
./bootstrap.sh --repo "$SANDBOX" --profile algoinsight     # профиль семейства
./bootstrap.sh --repo "$SANDBOX" --baseline-target "Newly available"  # целевой Baseline MWG
./bootstrap.sh --repo "$SANDBOX" --with-ci                 # дополнительно workflow в .github/

# Канонический корень (отдельный шаг, bootstrap его не создаёт)
cd "$SANDBOX" && archcore init                             # создаёт .archcore/

# Проверки kit
make -C "$KIT" test                                        # регрессионные тесты
make -C "$KIT" verify                                      # dry-run → apply → повторный apply → дерево
make -C "$KIT" lint                                        # shellcheck (иначе пропуск)
make -C "$KIT" audit REPO="$SANDBOX"                       # read-only трассируемость/метрики
# Процессные read-only проверки контура (по установленному NEUTRAL_ROOT)
make -C "$KIT" drift REPO="$SANDBOX"                       # drift против manifest.json
make -C "$KIT" docs-lint REPO="$SANDBOX"                   # ссылки и токены документации
make -C "$KIT" debt REPO="$SANDBOX"                        # ratchet структурного долга
make -C "$KIT" risk REPO="$SANDBOX"                        # маршрут риска изменений (Gate 5)
make -C "$KIT" skills REPO="$SANDBOX"                      # индекс скиллов (advisory)
make -C "$KIT" context REPO="$SANDBOX" SCOPE=standard ARGS="--execution src/x.py"
```

Флаги `bootstrap.sh`: `--repo PATH` (**обязателен**), `--host NAME`, `--project-name NAME`,
`--doc-root PATH`, `--baseline-target BL`, `--profile NAME`, `--with-ci`, `--dry-run`, `--no-backup`.

Авто-детект `DOC_ROOT`: первый существующий из кандидатов адаптера хоста
(`HOST_DOC_ROOT_CANDIDATES`; по умолчанию `docs/spec` → `docs`), иначе `DOC_ROOT_DEFAULT`
профиля.

Аудит трассируемости напрямую (`python3`, stdlib, read-only):

```bash
python3 "$KIT/template/tools/sdd_audit.py" --repo "$SANDBOX" --trace
python3 "$KIT/template/tools/sdd_audit.py" --repo "$SANDBOX" --metrics
python3 "$KIT/template/tools/sdd_audit.py" --repo "$SANDBOX" --trace --metrics --json
python3 "$KIT/template/tools/sdd_audit.py" --repo "$SANDBOX" --docs-root .archcore --docs-root docs/spec
```

## Чего bootstrap не делает

- не создаёт `.archcore/` — это отдельный `archcore init`;
- не делает `commit` / `push` / `merge` / PR / deploy;
- без `--with-ci` не ставит CI; branch protection не настраивает никогда;
- не трогает пользовательские skills, specs и documents; исключение —
  toolkit-managed `egm-review/SKILL.md`, который обновляется из kit;
- не читает и не пишет секреты (MCP-конфиг — только env-ссылки и абсолютные пути).

Правила, managed-блок AGENTS и копии kit обновляются: идемпотентность не гарантирует
сохранение ручных правок в них. Бэкап A создаётся один раз; существующий CI сохраняется.
Симлинки в управляемых путях запрещены. `make verify` требует Archcore CLI в `PATH`.

## Поля host.conf

```text
HOST_NAME            имя хоста (= имя каталога)
HOST_STATUS          reference | verify
HOST_NEUTRAL_ROOT    куда класть каноническое содержимое
HOST_RULES_DIR       каталог файлов правил
HOST_SKILLS_DIR      каталог процедур/skill
HOST_AGENTS_FILE     файл managed-блока правил репозитория (AGENTS.md | CLAUDE.md | …)
HOST_RULE_FRONTMATTER  trae | claude | none — формат YAML-шапки правил
HOST_DOC_ROOT_CANDIDATES  кандидаты авто-детекта DOC_ROOT
HOST_MCP_PATH        путь MCP-конфига в целевом репозитории
HOST_MCP_TEMPLATE    шаблон MCP-конфига (путь относительно template/)
HOST_MCP_MODE        merge-json | write-file | merge-toml | none
HOST_MCP_JSON_KEY    (merge-json) ключ-контейнер: mcpServers | mcp
HOST_MCP_JSON_UNION  (merge-json, опц.) ключи-списки для объединения
HOST_TRIAGE_SKILL    имя процедуры triage (первый шаг); none = встроенная
HOST_REVIEW_SKILL    имя post-code review (Gate 5); none = встроенная
HOST_SUBAGENTS       yes | no | verify
HOST_HOOKS           <фаза/механизм>
HOST_GRAPHIFY_PLATFORM платформа Graphify (обязательна, если профиль включает установку)
```

Реестр: `template/hosts/hosts.conf` — `HOSTS="trae codex opencode pi claude gemini generic"`
(`trae` — reference, остальные — verify). Шаблон MCP лежит **внутри каталога хоста**
(`template/hosts/<NAME>/`), а `HOST_MCP_TEMPLATE` указывает путь **относительно `template/`**.

## Токены рендера

```text
{{PROJECT_NAME}} {{REPO_PATH}} {{ARCHCORE_BIN}} {{DOC_ROOT}} {{BASELINE_TARGET}}
{{HOST}} {{HOST_STATUS}} {{NEUTRAL_ROOT}} {{RULES_DIR}} {{SKILLS_DIR}}
{{TRIAGE_SKILL}} {{REVIEW_SKILL}}
```

Правила не содержат host-специфичных путей — раскладку задаёт адаптер из `host.conf`.

## Строки отчёта агента

```text
scope=<trivial|small|standard|complex|debug|vague|onboard>, loading=<skills>
context: scope=<x>, sources=[.archcore/SPEC-12, ADR-3, docs/spec/...], graph=on|off
```

Если подходят несколько `scope` — выбирается **меньший**. `.env` и секреты в контекст
не попадают никогда.

## Девять гейтов

| # | Gate | Когда | Условие прохода | Доказательство |
|---|---|---|---|---|
| 1 | design | до утверждения спеки | Goldfish-ревью (`egm-review`), `BLOCK` закрыты | отчёт + evidence |
| 2 | spec approval | утверждение спеки | `review → approved` | `lifecycle:` + evidence |
| 3 | plan | после плана (изменение >1 файла) | план утверждён пользователем | план + evidence |
| 4 | convergence | перед review | клаузы закрыты/отложены, orphan нет, расхождения разобраны | запись в evidence |
| 5 | review | после реализации | review-skill хоста пройден, findings закрыты | отчёт + evidence |
| 6 | security/privacy/licensing | перед merge | секреты/PII/лицензии проверены | `security:` в evidence |
| 7 | approval | перед commit/push/merge/PR/deploy | явное разрешение пользователя | разрешение |
| 8 | CI | на PR | обязательные проверки зелёные | ссылка на CI run |
| 9 | observation | после выката | сигналы спеки проверены, дрейф оформлен | evidence / новый пакет |

Разграничение ревью: `egm-review` — **пре-код** (design gate, роем read-only персон,
нулевой контекст); review-skill хоста — **пост-код** (review gate, по диффу перед merge).
Формат отчёта: `BLOCK` (нельзя мержить) / `FIX` (до мержа или отложить с причиной) /
`NIT` (мелочь).

## Пакет спецификации и статусы

Состав пакета: `SPEC.md` (spec), `PLAN.md` (plan), `DESIGN.md`/ADR, `RESEARCH.md`
(research), `EVIDENCE.md` (evidence, `process/evidence`), `TRACE` (relations).
Единица управления — **пакет** (один владелец, один жизненный цикл, один evidence).

```text
draft → review → approved → implemented → verified → superseded
                     │            │            │
                     └────────────┴────────────┴──► rejected
```

Инструмент Archcore знает **грубую** шкалу (`draft`/`accepted`/`rejected`): до `approved` — `draft`,
с `approved` — `accepted`, отклонение — `rejected`. Точный шаг хранится в поле `lifecycle:` и в `TRACE`.

## Типы связей (TRACE)

| Тип | Направление | Смысл |
|---|---|---|
| `satisfies` | требование → источник намерения | удовлетворяет цель/ограничение |
| `refines` | артефакт → артефакт | уточняет/детализирует |
| `implements` | код → требование | реализация удовлетворяет требованию |
| `verifies` | тест → требование | проверка подтверждает требование |
| `derives-from` | артефакт → артефакт | выведен из |
| `depends-on` | артефакт → артефакт | зависимость порядка/данных |
| `mitigates` | решение → риск | снимает риск |
| `supersedes` | новый → старый | заменяет версию |

Требование покрыто, если стоит **целью** связи `implements`/`verifies`
(справа: `module implements R-001`, `test verifies R-001`). Нетипизированная «ссылка»
графом не считается. Orphan — узел без обязательных связей; blast radius — обход графа
перед изменением требования.

Файловый аудитор не проверяет существование кода или выполнение тестов. Без требований
completeness = `null`. Коллизии ID, ошибки чтения/frontmatter и неверные явные корни
дают код `2` без частичного отчёта. Его read-only доступ к `.archcore` разрешён;
записи туда выполняются только через MCP.

## Метрики SDD (индикаторы спеки, не KPI людей)

| Метрика | Формула | Ориентир |
|---|---|---|
| Trace completeness | требования с `implements` и `verifies` ÷ всего | ≥ 0.9 |
| Orphan count | orphan-требований + реализаций + документов | 0 (или объяснены) |
| Gate pass rate | гейты с первого раза ÷ всего гейтов | рост |
| Spec churn | изменения после `approved` ÷ всего изменений | умеренный |
| Rework rate | возвраты `implemented → draft/review` ÷ пакетов | низкий |
| Lead time | от `approved` до `verified` | стабильный |

## Три вида дрейфа

- **spec-drift** — код/поведение ушло от спеки;
- **observation-drift** — реальность не подтверждает допущения/outcomes спеки;
- **temporal-drift** — спека устарела по времени (зависимости, окружение).

Дрейф оформляется **новым пакетом** (или правкой через MCP `update_document`) со связью
`supersedes`, а не «тихой» правкой кода.

## Карта kit

```text
bootstrap.sh          идемпотентное применение контура
Makefile              help / bootstrap / dry-run / test / verify / audit / lint
template/
  rules/              sdlc-core.md (alwaysApply), sdlc-gates.md (гейты)
  hosts/<NAME>/       host.conf + шаблон MCP-конфига; hosts.conf — реестр
  spec-package/       пакет спецификации, статусы, convergence, evidence
  contracts/          контракты ролей (input/output/permissions)
  context/            compilation.md — компиляция контекста по scope
  metrics/            sdd-metrics.md
  playbooks/          команды test/lint/build/typecheck по стекам (web.md — Baseline MWG)
  profiles/<NAME>/    профиль: добавочные разделы правил + profile.conf
  tools/sdd_audit.py  read-only трассируемость и метрики
  tools/web-legacy-scan.py  read-only скан legacy-практик веб-стека
  tools/context-pack.py  сборка контекста под scope (Mandatory workflow п.4)
  tools/review-risk.py  маршрут/скоринг изменений перед review (Gate 5)
  tools/toolkit-drift.py  drift управляемого контента против manifest.json
  tools/docs-lint.py  линт ссылок и токенов документации
  tools/debt-ratchet.py  ratchet структурного долга
  tools/skill-index.py  индекс/рекомендации скиллов (advisory)
```

Правка процесса — только в `template/`, затем раскатка `bootstrap.sh`; решение ядра —
в `DECISIONS.md` (`D-kN`), изменение состава — в `CHANGELOG.md`.
