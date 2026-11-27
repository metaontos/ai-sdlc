# Внутренний (само-) аудит kit ai-sdlc

Дата: 2026-11-27. Объект: ai-sdlc @ `7845d70` (`fix(kit): закрыть A01–A13 внешнего аудита и раздел 4 (универсальность хостов)`) **в рабочем дереве с незакоммиченными правками раунда 2** (25 изменённых файлов). Аудит выполнен read-only по контракту [AUDIT-PROMPT.md](AUDIT-PROMPT.md); репозиторий не менялся.

## 1. Резюме

Проект в рабочем состоянии: все заявленные жёсткие инварианты подтверждены (host-agnostic/zero-dependency ядро, read-only инструменты, контракт токенов, идемпотентность, fail-first границ обязательных ресурсов). `make test` — 146/146 `OK`; `make verify` — идемпотентно; `bash -n`, `py_compile`, `git diff --check`, `archcore doctor` — без ошибок. Найдено 5 дефектов уровня FIX/NIT: устаревшие утверждения в документе, который читают внешние аудиторы (`AUDIT-PROMPT.md`), и непустой `archcore check` на собственном `.archcore`. **Блокирующих находок (BLOCK) нет**; дефекты не влияют на установку контура, но занижают точность инструкций внешнего аудита и чистоту dogfood-среза.

## 2. Повторная проверка заявленных инвариантов

- **Ядро host-agnostic и zero-dependency (только python3 stdlib, без сетевых вызовов) — подтверждён.** `template/tools/*.py` импортируют только stdlib (`argparse/json/os/pathlib/re/subprocess/sys`); `subprocess` вызывает локальный `git`, сетевых вызовов нет. В [bootstrap.sh](bootstrap.sh) нет `curl`/`wget`/`http(s)://`/`pip install`; `tomllib`/`tomli` — опциональный импорт. 7 раскладок хостов применяются одинаковым ядром.
- **Инструменты read-only — подтверждён.** `template/tools/sdd_audit.py` и [web-legacy-scan.py](template/tools/web-legacy-scan.py) только читают вход и печатают отчёт (stdout/`--json`); записи в целевой репозиторий нет.
- **Контракт токенов — подтверждён.** `declared` в [test_round6_audit.py](tests/test_round6_audit.py#L72-L75) (10 токенов) совпадает с `TOKENS` в [bootstrap.sh](bootstrap.sh#L335-L349); тест `test_templates_use_only_declared_tokens` входит в 146 зелёных.
- **Идемпотентность (`make verify`) — подтверждён.** `make verify` → `OK: dry-run чист` + `OK: идемпотентно`. Дополнительно повторный apply прогнан по всем 7 хостам — снапшот дерева не меняется (см. §5).
- **Границы обязательных ресурсов (`required_groups`, fail-first без traceback) — подтверждён.** `required_groups` присутствует в [bootstrap.sh](bootstrap.sh#L271-L283); регрессии неполного комплекта зелёные.

## 3. Новые находки

### A01. Устаревшее перечисление хостов в промпте внешнего аудита
Вердикт: FIX
Серьёзность: minor
Где: [AUDIT-PROMPT.md:23](AUDIT-PROMPT.md#L23)
Воспроизведение: `sed -n '23p' AUDIT-PROMPT.md` → «содержит адаптеры хост-агентов (template/hosts/: trae, codex, opencode, pi)». Фактически `HOSTS="trae codex opencode pi claude gemini generic"` ([hosts.conf](template/hosts/hosts.conf#L4)) и существуют каталоги `template/hosts/{claude,gemini,generic}/`. Тот же файл ниже (стр. 98–99) перечисляет все 7 хостов корректно — расхождение внутри одного документа.
Рекомендация: заменить перечень на полный (`trae, codex, opencode, pi, claude, gemini, generic`) или сослаться на `template/hosts/hosts.conf` как источник истины.

### A02. Устаревшее число тестов «116»
Вердикт: FIX
Серьёзность: minor
Где: [AUDIT-PROMPT.md:27](AUDIT-PROMPT.md#L27); [CHANGELOG.md:54](CHANGELOG.md#L54)
Воспроизведение: `make test` → `Ran 146 tests … OK (skipped=3)`. В промпте указано «tests/, 116 тестов»; в `CHANGELOG.md` (секция `[Unreleased]`) — «Покрытие — `tests/test_round8_audit.py` (всего 116 тестов)». Расхождение — 30 тестов (раунды 9–10).
Рекомендация: в `AUDIT-PROMPT.md` заменить число на 146 или на формулировку без числа («набор регрессионных тестов `tests/`»); в `CHANGELOG.md` — либо не указывать текущий итог в записи о конкретной интеграции, либо обновить до актуального.

### A03. Список хостов в методичке неполон
Вердикт: NIT
Серьёзность: informational
Где: [sdd-methodology.md:6](docs/methodology/sdd-methodology.md#L6)
Воспроизведение: строка «не привязана к конкретному хосту (TRAE, Codex, opencode, pi agent и др.)» — не упомянуты `claude`, `gemini`, `generic`. Смягчено оборотом «и др.», поэтому не FIX.
Рекомендация: добавить три хоста или заменить на нейтральное «(TRAE, Codex, opencode, Claude Code, Gemini, generic и др.)».

### A04. Блок «Состав» в README не упоминает CHANGELOG.md
Вердикт: NIT
Серьёзность: informational
Где: [README.md:79-110](README.md#L79-L110)
Воспроизведение: файл [CHANGELOG.md](CHANGELOG.md) есть в корне и версионируется (`git ls-files` его содержит), но в перечне корневых файлов блока «Состав» отсутствует.
Рекомендация: добавить строку `CHANGELOG.md` в блок «Состав».

### A05. `archcore check` не пуст на собственном `.archcore` (dogfood-срез)
Вердикт: NIT
Серьёзность: informational
Где: `.archcore/` (репозиторий целиком)
Воспроизведение: `archcore check --project .` → `{"documents":1,"totals":{"dangling_code_citation":1},"findings":[{"kind":"dangling_code_citation","subject":"spec-1.spec","evidence":"audit-external-gemini-2026-11-27.md","count":1}]}`. При этом файла `spec-1.spec*` нет ни в рабочем дереве (`find . -name '*spec-1*'` пусто), ни в индексе (`git ls-files | grep archcore` → только `settings.json` и `web/…spec.md`), ни в истории (`git log --all -- '.archcore/spec-1.spec.md'` пусто). Сам dogfood-документ `.archcore/web/web-modern-web-guidance-integration.spec.md` на `audit-external-gemini-2026-11-27.md` не ссылается; `archcore doctor` → `All checks passed!`. То есть вывод стабильно воспроизводится, но root cause в дереве не подтверждается — вероятен стейл-индекс archcore (документ когда-то создавался через MCP `--project` на этот репозиторий; `.trae/mcp.json` указывает archcore сюда).
Рекомендация: пересоздать/почистить индекс archcore (`archcore doctor`/повторный `init`) и добиться пустого `archcore check`; если артефакт неустраним на стороне archcore — зафиксировать это ожидание в [CHECKLIST.md](CHECKLIST.md). До выяснения — informational без правок репозитория.

## 4. Универсальность для разных агентов разработки

Контур хост-агностичен: ядро (`bootstrap.sh`, `template/rules/`, `template/spec-package/`, `template/tools/`) не содержит путей/имён конкретного агента; специфика вынесена в `template/hosts/<NAME>/host.conf`, а адресация идёт через токены `{{NEUTRAL_ROOT}}`/`{{RULES_DIR}}`/`{{SKILLS_DIR}}` и ключ `HOST_AGENTS_FILE`.

- Реестр [hosts.conf](template/hosts/hosts.conf#L4) содержит 7 хостов: `trae` (reference), `codex`, `opencode`, `pi`, `claude`, `gemini`, `generic`. Все 7 имеют `host.conf`; `bootstrap.sh --host` разрешает их из реестра, неизвестный хост — fail-first ([hosts.conf](template/hosts/hosts.conf), [bootstrap.sh:100](bootstrap.sh#L100)).
- Матрица возможностей в [template/hosts/README.md:74-78](template/hosts/README.md#L74-L78) описывает все 7 хостов (постоянные инструкции, процедуры, инструменты/MCP) — неполноты нет.
- Режимы MCP покрывают раскладки: `merge-json` (trae/claude/gemini/generic), `merge-toml` (codex), `write-file`/`none` (opencode/pi). Для `generic` MCP выключен (`HOST_MCP_MODE=none`) — archcore не требуется.

| Хост | Что host-специфично | Что улучшить |
|---|---|---|
| trae (reference) | `.trae/rules` + `AGENTS.md`, MCP `.trae/mcp.json` | — |
| codex | `AGENTS.md` + `.codex/config.toml` (merge-toml) | статус `verify` — сверить на живом хосте (вне рамок read-only аудита) |
| opencode | `AGENTS.md` + `opencode.json` | то же |
| pi | `AGENTS.md`, MCP нет | то же |
| claude | `CLAUDE.md` + YAML `paths:`, `.mcp.json` | то же |
| gemini | `GEMINI.md` + `.gemini/settings.json` | то же |
| generic | `AGENTS.md`, без MCP | — |

Добавление нового хоста локально: скопировать `template/hosts/generic/`, заполнить `host.conf`, добавить имя в `hosts.conf`, при необходимости — шаблон MCP. Покрытие регрессиями автоматическое: `all_hosts()` в [test_regressions.py](tests/test_regressions.py#L18-L27) читает реестр динамически, поэтому новый хост сразу попадает в тесты раскладок/идемпотентности. Блокеров для расширения не найдено; процедура описана в [template/hosts/README.md](template/hosts/README.md#L87-L94).

## 5. Проверки

| Команда | Результат |
|---|---|
| `make test` | `Ran 146 tests in ~20s — OK (skipped=3)`, rc=0 (3 skip — отсутствие `tomllib`/`tomli` на локальном Python 3.9.6) |
| `make verify` | `OK: dry-run чист`; `OK: идемпотентно`; дерево раскладки trae выведено, rc=0 |
| `make lint` | `shellcheck не установлен — пропуск`, rc=0 |
| `make audit REPO=.` | документов 26; требований 0; связей 4 (`implements:2, verifies:1, refines:1`); `trace completeness: <нет требований>`; статусы `{accepted:1, <none>:25}`; lifecycle `{approved:1, <none>:25}`; коммитов 10 |
| `bash -n bootstrap.sh` | OK (rc=0) |
| `python3 -m py_compile template/tools/*.py` | OK (rc=0) |
| `git diff --check` | OK (rc=0) |
| повторный apply × 7 хостов (одноразовые git-репо, `PATH` с stub `archcore`) | trae/codex/opencode/pi/claude/gemini/generic — first=0, second=0, `idempotent=OK` для всех |
| `archcore check --project .` | `{"documents":1,"totals":{"dangling_code_citation":1}, …}` — см. A05 |
| `archcore doctor` | `All checks passed!` (плюс информационные предупреждения о тегах, использованных один раз) |
| проверка относительных Markdown-ссылок (stdlib-скрипт по всем `*.md`) | `BROKEN_LINKS=0` |
| `grep 'convergence'` по `*.md` | стадия присутствует во всех ожидаемых документах (METHODOLOGY, CHECKLIST, sdlc-core/sdlc-gates, spec-package, курс, agents-sdlc-block) |
| непрерывность `DECISIONS.md` (D-k*) | D-k1…D-k35 без пропусков |

## 6. Ограничения

- **shellcheck отсутствует** локально → `make lint` фактически не выполнен (пропуск). Статическая проверка `bootstrap.sh` ограничена `bash -n`.
- **Python 3.9.6**: нет `tomllib`/`tomli` → 3 TOML-теста пропущены (`skipped=3`). Логика `merge-toml` покрыта, но не проверена парсером локально; на Python ≥3.11 они выполняются.
- **Живая интеграция хостов со статусом `verify`** (codex/opencode/pi/claude/gemini) не проверялась: это требует запуска реальных агентов/MCP, что вне рамок read-only аудита (и явно исключено в README).
- **A05**: точный root cause `dangling_code_citation` в дереве репозитория не изолирован (файла-субъекта нет) — вывод стабильно воспроизводится, но атрибуция к archcore-индексу предположительна, поэтому находка понижена до informational.
- Аудит выполнен на **рабочем дереве** (`HEAD=7845d70` + незакоммиченные правки раунда 2), поэтому номера строк в находках относятся к текущему рабочему состоянию, а не к коммиту.
- Сеть, ключи и секреты не использовались; `.env` не читался.
