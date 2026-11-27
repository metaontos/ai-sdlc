# Внешний аудит kit `ai-sdlc` (раунд 2 — проверка доработок `3efb946 → 7845d70`)

- **Проект:** `https://github.com/metaontos/ai-sdlc`
- **Аудируемый коммит:** `7845d702b56f325813a86e918739a4ac7c785c96` (`fix(kit): закрыть A01–A13 внешнего аудита и раздел 4 (универсальность хостов)`)
- **Базовый коммит раунда 1:** `3efb946947c0e1836b72446e8aa3e686cc4629bc` (дельта: 1 коммит, 61 файл, `+1151 / -379`)
- **Дата аудита:** 2026-11-27
- **Аудитор:** Gemini (независимый аудит, раунд 2)

---

## 1. Область и воспроизводимость

- **Среда проверок:**
  - Изолированный POSIX-контейнер Docker `ai-sdlc-audit:local` (`--network none`, read-only монтирование клона `/src`, копирование в одноразовый `/tmp/kit` внутри контейнера): `Python 3.14.7`, `GNU bash 5.2.37(1)-release`, `GNU Make 4.4.1`, `ShellCheck 0.10.0`, `archcore v0.15.9`, `graphify 0.9.121`.
  - Клон выполнен с `-c core.autocrlf=false` (оригинальные LF); все проверки выполнялись в одноразовых песочницах без модификации репозитория `ai-sdlc`, без сети, ключей и секретов.
  - Дополнительные нативные проверки на Windows для переносимости `sdd_audit.py` и `web-legacy-scan.py` (`A09`).
- **Проверенные артефакты:** `bootstrap.sh` (целиком, 686 строк), `Makefile`, `README.md`, `METHODOLOGY.md`, `ONBOARDING.md`, `CHECKLIST.md`, `DECISIONS.md`, `CHANGELOG.md`, `PROMPT.md`, `template/agents-sdlc-block.md`, `template/rules/{sdlc-core,sdlc-gates}.md`, `template/spec-package/*`, `template/tools/{sdd_audit.py,web-legacy-scan.py,README.md}`, `template/skill/{egm-review,ai-sdlc-bootstrap}/SKILL.md`, `template/hosts/` (`README.md`, `hosts.conf`, все 7 `host.conf` и все MCP-шаблоны), `template/playbooks/web.md`, `.archcore/web/web-modern-web-guidance-integration.spec.md`, `docs/methodology/sdd-methodology.md`, `docs/course/*`, `docs/reference/*`, `tests/test_regressions.py`, `tests/test_repeat_audit.py`, `tests/test_round6_audit.py`, `tests/test_round8_audit.py`, `tests/test_round9_audit.py`, полный diff `3efb946..7845d70`.

### Результаты обязательных команд (дословно)

| Команда | Код | Результат |
|---|---|---|
| `git rev-parse HEAD` | `0` | `7845d702b56f325813a86e918739a4ac7c785c96` |
| `make test` | `0` | `Ran 128 tests in 40.310s` — `OK` |
| `make verify` | `0` | `OK: dry-run чист`; `OK: идемпотентно`; итоговое дерево — 34 пути |
| `make lint` | `0` | `OK: shellcheck` (реальный `ShellCheck 0.10.0`) |
| `make audit REPO=/tmp/kit` | `0` | `документов: 26; требований: 0; связей: 0; trace completeness: <нет требований>; по статусу: {'draft': 1, '<none>': 25}; по lifecycle: {'<none>': 26}; коммитов, затрагивающих документацию: 10` |
| `bash -n bootstrap.sh` | `0` | пустой вывод |
| `git diff --check` | `0` | пустой вывод |
| `python3 -m py_compile template/tools/*.py` | `0` | пустой вывод |
| `./bootstrap.sh --repo /tmp/dryrun --dry-run` | `0` | 31 строка `[dry-run] created ...`, `Dry-run завершён. Изменения не применялись.`, `DRYRUN_LEFTOVER=` (ничего не записано) |
| Повторный apply на чистых песочницах по всем 7 хостам (`trae`, `codex`, `opencode`, `pi`, `claude`, `gemini`, `generic`) | `0` | Для всех 7 хостов: `rc1=0`, `rc2=0`, `git status --porcelain` пуст |
| `bootstrap.sh` без `archcore` в `PATH` | `0` / `1` | `pi`, `generic` → `rc=0`; `trae`, `codex`, `claude`, `gemini`, `opencode` → `rc=1` (`Ошибка: archcore не найден в PATH`) |
| `archcore check` (`v0.15.9`) на `/tmp/kit` | `0` | `{"documents":1,"totals":{"dangling_code_citation":1,"draft_cited_by_code":1},"findings":[{"kind":"dangling_code_citation","subject":"spec-1.spec","evidence":"audit-external-gemini-2026-11-27.md","count":1},{"kind":"draft_cited_by_code","doc":".archcore/web/web-modern-web-guidance-integration.spec.md","evidence":"DECISIONS.md","count":2,"status":"draft"}]}` |
| Живой `archcore mcp` (`v0.15.9`) + `sdd_audit.py` | `0` | 11 инструментов (`add_relation`..`update_document`); создание `spec`, `evidence`, `research`, `plan` с lowercase-kebab `filename` успешно; `# Meta` (`id: SPEC-001`, `lifecycle: review`) сохраняется и читается `sdd_audit.py` (`trace_completeness: 1.0`, `by_lifecycle: {"<none>": 3, "review": 1}`) |
| Живой `graphify 0.9.121` (`--profile algoinsight`, повторный apply) | `0` / `1` | `trae`/`codex`/`opencode`/`pi`/`claude`: `rc1=0 rc2=0 dirty=[]`; `generic`: `rc=1` (fail-first, нет `HOST_GRAPHIFY_PLATFORM`); `gemini`: `rc1=0 rc2=0 dirty=[ M .gemini/settings.json.graphify-bak]` |
| Проверка относительных Markdown-ссылок и токенов | `0` | 0 битых относительных ссылок (40 совпадений — только `file:///Users/...` в исторических `audit-repeat/round3/round4-*.md`); `UNKNOWN_TOKENS={}`; 0 вхождений `/Users/` и `aleksandrelizarov` вне `audit-*.md` |
| Нативно Windows: `sdd_audit.py` + `web-legacy-scan.py` | `0` | `sdd_audit.py` разрешил `docs/a.md/R-001` (`trace_completeness: 0.5`); `web-legacy-scan.py` вернул POSIX-путь `src/app.js` |

<details>
<summary>План `./bootstrap.sh --repo /tmp/dryrun --dry-run` (дословно)</summary>

```text
Репозиторий:  /tmp/dryrun
Хост:         trae
Проект:       dryrun
DOC_ROOT:     <не найден — нейтральная формулировка>
Baseline:     <по умолчанию MWG>
Профиль:      <нет>
archcore:     /usr/local/bin/archcore
Режим:        dry-run
with-ci:      0

[dry-run] Бэкап состояния A: /tmp/dryrun/.sdlc-backup-A
[dry-run] created   /tmp/dryrun/.trae/rules/sdlc-core.md
[dry-run] created   /tmp/dryrun/.trae/rules/sdlc-gates.md
[dry-run] created   /tmp/dryrun/.trae/mcp.json
[dry-run] created   /tmp/dryrun/.trae/ai-sdlc/playbooks/README.md
[dry-run] created   /tmp/dryrun/.trae/ai-sdlc/playbooks/android.md
[dry-run] created   /tmp/dryrun/.trae/ai-sdlc/playbooks/ios.md
[dry-run] created   /tmp/dryrun/.trae/ai-sdlc/playbooks/kotlin-jvm.md
[dry-run] created   /tmp/dryrun/.trae/ai-sdlc/playbooks/node.md
[dry-run] created   /tmp/dryrun/.trae/ai-sdlc/playbooks/python.md
[dry-run] created   /tmp/dryrun/.trae/ai-sdlc/playbooks/web.md
[dry-run] created   /tmp/dryrun/.trae/ai-sdlc/agents/egm-comprehension.md
[dry-run] created   /tmp/dryrun/.trae/ai-sdlc/agents/egm-critic.md
[dry-run] created   /tmp/dryrun/.trae/ai-sdlc/agents/egm-readiness.md
[dry-run] created   /tmp/dryrun/.trae/ai-sdlc/agents/egm-zoom-out.md
[dry-run] created   /tmp/dryrun/.trae/ai-sdlc/spec-package/README.md
[dry-run] created   /tmp/dryrun/.trae/ai-sdlc/spec-package/SPEC.tmpl.md
[dry-run] created   /tmp/dryrun/.trae/ai-sdlc/spec-package/evidence-bundle.md
[dry-run] created   /tmp/dryrun/.trae/ai-sdlc/spec-package/observation-loop.md
[dry-run] created   /tmp/dryrun/.trae/ai-sdlc/spec-package/security-checklist.md
[dry-run] created   /tmp/dryrun/.trae/ai-sdlc/spec-package/traceability.md
[dry-run] created   /tmp/dryrun/.trae/ai-sdlc/contracts/README.md
[dry-run] created   /tmp/dryrun/.trae/ai-sdlc/context/compilation.md
[dry-run] created   /tmp/dryrun/.trae/ai-sdlc/metrics/sdd-metrics.md
[dry-run] created   /tmp/dryrun/.trae/ai-sdlc/hosts/README.md
[dry-run] created   /tmp/dryrun/.trae/ai-sdlc/hosts/hosts.conf
[dry-run] created   /tmp/dryrun/.trae/ai-sdlc/tools/sdd_audit.py
[dry-run] created   /tmp/dryrun/.trae/ai-sdlc/tools/web-legacy-scan.py
[dry-run] created   /tmp/dryrun/.trae/ai-sdlc/tools/README.md
[dry-run] created   /tmp/dryrun/.trae/skills/egm-review/SKILL.md
[dry-run] created   /tmp/dryrun/AGENTS.md
[dry-run] created   /tmp/dryrun/.gitignore

Dry-run завершён. Изменения не применялись.
```

</details>

---

## 2. Вердикт

**Не готов к закрытию без исправлений: `1 BLOCK`, `6 FIX`, `1 NIT`.**

Коммит `7845d70` закрыл большую часть находок раунда 1 (включая `A01` для `AGENTS.md`, `A02`, `A05`, `A06`, `A07`, `A09`, `A13`, чистку `praxis-*` и совместимость `claude`/`gemini`/`opencode` с `archcore init --agent`), а `make lint` проходит на реальном `ShellCheck 0.10.0`. Однако заявление «все 13 находок закрыты» **не подтверждается**:

- 6 находок раунда 1 (`A03`, `A04`, `A08`, `A10`, `A11`, `A12`) закрыты лишь частично;
- в новом коде `7845d70` внесена критическая регрессия уровня **`BLOCK`** в `HOST_MCP_MODE=merge-toml` (`--host codex`: неэкранированный TOML, дубликат `[mcp_servers.archcore]` после `archcore init --agent codex-cli`, поглощение верхнеуровневых ключей, инъекция `# ai-sdlc-toolkit:end` через `REPO_PATH`), а также дефекты в `apply_rule_frontmatter` (`--host claude`), `parse_meta` (`sdd_audit.py`) и полное отсутствие тестов на новые адаптеры (`claude`, `gemini`, `generic`), `merge-toml` и правки `web-legacy-scan.py`.

### Верификация закрытия находок раунда 1 (`3efb946 → 7845d70`)

| Раунд 1 | Статус в `7845d70` | Факт проверки |
|---|---|---|
| `A01` [BLOCK] | **Закрыто** (для `AGENTS.md`), но регрессия класса в `merge-toml` (`B01`) | `validate_token_value` (`bootstrap.sh:289-291`) отвергает `<!--`/`-->` до записи (`rc=1`). Но `merge-toml` уязвим к `# ai-sdlc-toolkit:end` в `REPO_PATH` (`B01`). |
| `A02` [FIX] | **Закрыто** | C1 + `U+2028`/`U+2029` отвергаются в `bootstrap.sh:289`; `sdd_audit.py` использует единый `LINE_SPLIT_RE`. |
| `A03` [FIX] | **Частично** (`B06`) | `--baseline-target` валидируется по 3 значениям Baseline (`bootstrap.sh:313-320`). Но `.archcore/web/web-modern-web-guidance-integration.spec.md` не обновлён (`status: draft`, нет `# Meta`/`# Trace links`), `archcore check` всё ещё выдаёт `draft_cited_by_code`. |
| `A04` [FIX] | **Частично** (`B04`, `B06`) | В живом MCP `archcore v0.15.9` ядро работает (`# Meta`, 11 tools, `filename` kebab-case, `evidence`, `depends_on`, `rel:*`). Но в `parse_meta` есть 3 дефекта (`B04`), а в `DECISIONS.md:195` и 6 файлах курса остались `lifecycle:` в шапке и `EVIDENCE.md` как `research` (`B06`). |
| `A05` [FIX] | **Закрыто** | `rule_contents` собирается в памяти (`bootstrap.sh:474-493`); одна строка `created .../sdlc-core.md`, в `.sdlc-backup-A` 0 файлов. |
| `A06` [FIX] | **Закрыто** | `bootstrap.sh:69` проверяет `$# -ge 2`; `bootstrap.sh:104-106` делает точное сравнение слов без `grep -qw` (`..`, `-v`, `t.*` → `rc=1`). |
| `A07` [FIX] | **Закрыто** | `bootstrap.sh:523-545` отвергает JSONC и не-списочный `instructions` до записи (`rc=1`). |
| `A08` [FIX] | **Частично** (`B01`, `B02`, `B03`, `B07`) | Убраны `praxis-*`, добавлены `claude`/`gemini`/`generic`, `HOST_AGENTS_FILE`, `HOST_RULE_FRONTMATTER`, `HOST_DOC_ROOT_CANDIDATES`, `pi`/`generic` работают без `archcore`. Но сломан `codex` (`B01`), `claude` rules (`B02`), идемпотентность `gemini+graphify` (`B07`) и нет тестов (`B03`). |
| `A09` [FIX] | **Закрыто** | На Windows `sdd_audit.py` и `web-legacy-scan.py` используют `.as_posix()`; `README.md:178-181` фиксирует POSIX-требование для `Makefile`. |
| `A10` [FIX] | **Частично** (`B06`) | `sdd-methodology.md` синхронизирован, но `METHODOLOGY.md:79-80` и `CHECKLIST.md:50` всё ещё пропускают `convergence` (а `CHECKLIST.md:50` и Goldfish-ревью), в `METHODOLOGY.md:211` нет `merge-toml`. |
| `A11` [FIX] | **Частично** (`B06`) | `ONBOARDING.md:17` и `ai-sdlc-bootstrap/SKILL.md:29` всё ещё безусловно требуют `archcore --version`, `ONBOARDING.md:136` не упоминает `web-legacy-scan.py`, `DECISIONS.md` D-k15/D-k16 не обновлены, `CHANGELOG.md:161` ложно заявляет экранирование TOML. |
| `A12` [FIX] | **Частично** (`B05`, `B03`) | `scanned` отделён от `inconclusive`. Но `--path in_link/in.js` обходит запрет симлинков, `.html` даёт ложные JS/CSS срабатывания по прозе и тройной счёт в `by_category`, а тестов на A12 нет. |
| `A13` [NIT] | **Закрыто** | Персональный путь удалён из всех активных файлов, `__pycache__/` и `*.pyc` добавлены в `.gitignore`. |

---

## 3. Находки

### B01 [BLOCK] — `HOST_MCP_MODE=merge-toml` (`--host codex`) ломает валидность `.codex/config.toml`, дублирует таблицу после `archcore init --agent codex-cli`, искажает верхнеуровневые ключи и подвержен инъекции маркера

- **Где:** `bootstrap.sh:550-565`, `template/hosts/codex/mcp.config.toml.tmpl:7-9`, `CHANGELOG.md:161`.
- **Что не так:** Новый режим `merge-toml`, на который переведён адаптер `codex`, содержит четыре дефекта:
  1. **Отсутствует экранирование TOML-строк.** В отличие от `write-file` (`bootstrap.sh:501-505`), `merge-toml` (`bootstrap.sh:553`) подставляет `{{REPO_PATH}}` и `{{ARCHCORE_BIN}}` сырым `render(template_text)` внутрь строк в двойных кавычках (`command = "..."`, `args = [...]`). Любой путь с `"` или `\` (в том числе любой Windows-путь `C:\Users\...`) порождает синтаксически невалидный TOML и противоречит `CHANGELOG.md:161` («пути в MCP JSON/TOML экранируются»).
  2. **Дубликат `[mcp_servers.archcore]` при совместной работе с `archcore init --agent codex-cli`.** `archcore v0.15.9` записывает в `.codex/config.toml` секцию `[mcp_servers.archcore]` без managed-маркеров. Последующий `bootstrap.sh --host codex` завершается с `rc=0` и дописывает вторую секцию `[mcp_servers.archcore]`, делая файл невалидным TOML.
  3. **Нет валидации TOML и поломка верхнеуровневых ключей.** В отличие от `merge-json`, `merge-toml` не проверяет существующий и итоговый файл через stdlib `tomllib`: битый `[broken_header` принимается с `rc=0`. Кроме того, если в файле после `# ai-sdlc-toolkit:end` находится верхнеуровневый ключ (например `model = "gpt-5"`), в TOML он попадает внутрь таблицы `[mcp_servers.archcore]`, меняя семантику конфига Codex.
  4. **Инъекция managed-маркера через `REPO_PATH` (регрессия класса `A01`).** Валидный POSIX-путь `/tmp/toml-inj/# ai-sdlc-toolkit:end` проходит первый apply (`rc=0`), записывает строку `# ai-sdlc-toolkit:end` внутрь `args`, а повторный apply падает с `rc=1` из-за подсчёта подстрок `existing.count(TOML_END) == 2`, ломая идемпотентность.
- **Воспроизведение:**
  ```bash
  # 1) Неэкранированные кавычка и обратный слэш (Windows-путь)
  d='/tmp/toml-esc/quote"and\slash'
  mkdir -p "$d" && git -C "$d" init -q
  ./bootstrap.sh --repo "$d" --host codex
  python3 -c 'import tomllib, sys; tomllib.loads(open(sys.argv[1]).read())' "$d/.codex/config.toml"
  # → tomllib.TOMLDecodeError: Unclosed array (at line 9, column 57)
  # Для пути с 'C:\Users\dev\repo':
  # → tomllib.TOMLDecodeError: Invalid hex value (at line 9, column 55)

  # 2) Совместный запуск с реальным archcore v0.15.9
  d=/tmp/toml-dup; mkdir -p "$d" && git -C "$d" init -q
  (cd "$d" && archcore init --agent codex-cli)
  ./bootstrap.sh --repo "$d" --host codex        # rc=0!
  python3 -c 'import tomllib; tomllib.loads(open("/tmp/toml-dup/.codex/config.toml").read())'
  # → tomllib.TOMLDecodeError: Cannot declare ('mcp_servers', 'archcore') twice (at line 12, column 22)

  # 3) Верхнеуровневый ключ после маркеров поглощается таблицей [mcp_servers.archcore]
  # До apply: # ai-sdlc-toolkit:start\n# ai-sdlc-toolkit:end\n\nmodel = "gpt-5"\n
  # После apply tomllib.loads() возвращает:
  # {'mcp_servers': {'archcore': {'command': '...', 'args': [...], 'model': 'gpt-5'}}}

  # 4) Инъекция маркера через REPO_PATH ломает повторный apply
  d='/tmp/toml-inj/# ai-sdlc-toolkit:end'
  mkdir -p "$d" && git -C "$d" init -q
  ./bootstrap.sh --repo "$d" --host codex --project-name safe   # rc=0
  ./bootstrap.sh --repo "$d" --host codex --project-name safe
  # → rc=1: Ошибка: неверное число или порядок managed-маркеров в .../.codex/config.toml
  ```
- **Почему важно:** Нарушает базовый инвариант идемпотентности и делает проектный конфиг Codex неработоспособным в штатном сценарии (`archcore init --agent codex-cli` или путь со спецсимволами).
- **Рекомендация:**
  - В `merge-toml` применять то же JSON/TOML-экранирование строк для `TOKENS`, что и в `write-file` (`bootstrap.sh:503-505`), либо вынести единый хелпер `render_toml()`.
  - Перед слиянием валидировать существующий `.codex/config.toml` через stdlib `tomllib.loads()` (fail-first при битом TOML); проверять наличие конфликтующей таблицы `[mcp_servers.archcore]` вне managed-блока (отказ fail-first с явной подсказкой или обновление секции), а также проверять итоговый текст `tomllib.loads(new_text)` до записи.
  - Искать `TOML_START`/`TOML_END` только как целые строки (`^\s*# ai-sdlc-toolkit:(start|end)\s*$`), а не произвольные подстроки, и запрещать размещение managed-блока перед незаголовочными top-level ключами (всегда добавлять в конец файла при первичном встраивании и предупреждать/отказывать, если после `TOML_END` идут не-табличные ключи).

---

### B02 [FIX] — Некорректная трансформация frontmatter правил для `claude` (пустой `paths:`) и пропуск `apply_rule_frontmatter` для профильных файлов правил

- **Где:** `bootstrap.sh:348-376`, `bootstrap.sh:480-490`, `template/rules/sdlc-core.md:1-5`, `template/rules/sdlc-gates.md:1-5`.
- **Что не так:**
  1. В обоих базовых правилах строка `globs:` пуста (`alwaysApply: true` у `sdlc-core.md`, `alwaysApply: false` у `sdlc-gates.md`). При `HOST_RULE_FRONTMATTER=claude` функция `apply_rule_frontmatter()` (`bootstrap.sh:370-373`) превращает пустой `globs:` в пустой `paths:` (`null` в YAML) и удаляет `alwaysApply:`. В итоге оба файла `.claude/rules/sdlc-core.md` и `.claude/rules/sdlc-gates.md` получают пустой ключ `paths:` без списка глобов, хотя в Claude Code для unconditional rules ключ `paths` опускается целиком (а пустой/null `paths:` невалиден либо неоднозначен).
  2. При добавлении профилем нового файла правил (`template/profiles/<NAME>/rules/extra.md`, отсутствующего в `template/rules/`) ветка `bootstrap.sh:483-489` кладёт его в `rule_contents[src.name]` **без** вызова `apply_rule_frontmatter(content, rule_frontmatter)`.
- **Воспроизведение:**
  ```bash
  # 1) --host claude генерирует пустой `paths:` в обоих правилах
  ./bootstrap.sh --repo /tmp/claude-check --host claude
  head -n 5 /tmp/claude-check/.claude/rules/sdlc-core.md
  # ---
  # description: Основные правила AI-SDLC для задач в проекте claude-check
  # paths:
  # ---

  # 2) Профильное правило extra.md с TRAE-шапкой на --host claude сохраняет globs:/alwaysApply:
  # После apply /tmp/claude-prof/.claude/rules/extra.md содержит:
  # ---
  # description: Extra rule
  # globs:
  # alwaysApply: true
  # ---
  ```
- **Почему важно:** Генерируемые `.claude/rules/*.md` не соответствуют формату Claude Code, а профильные правила для всех хостов с `HOST_RULE_FRONTMATTER=claude|none` протекают с TRAE-шапкой.
- **Рекомендация:** В `apply_rule_frontmatter` для `mode == "claude"` опускать ключ `paths:`, если значение `globs:` пустое (и оставлять его только при непустом списке глобов); в `bootstrap.sh:483-489` применять `apply_rule_frontmatter(content, rule_frontmatter)` и к новым профильным правилам (когда `not base.is_file()`).

---

### B03 [FIX] — Новые адаптеры (`claude`, `gemini`, `generic`), режим `merge-toml`, ключи `HOST_*` и правки `web-legacy-scan.py` (A12) не покрыты регрессионными тестами

- **Где:** `tests/test_regressions.py:93,104`, `tests/test_repeat_audit.py:52,83`, `tests/test_round9_audit.py:11-137`, `README.md:197`.
- **Что не так:**
  - Поиск по всем `tests/*.py` показывает **0** упоминаний `claude`, `gemini`, `generic`, `merge-toml`, `HOST_AGENTS_FILE`, `HOST_RULE_FRONTMATTER`, `HOST_DOC_ROOT_CANDIDATES`.
  - `test_all_hosts_are_idempotent` (`tests/test_regressions.py:104`), `test_installed_host_registry_exists_for_every_host` и `test_graphify_uses_the_selected_host` (`tests/test_repeat_audit.py:52,83`) по-прежнему перебирают только старые 4 хоста (`trae`, `codex`, `opencode`, `pi`), хотя `README.md:197` утверждает: «`make test` проверяет регрессии всех раскладок хостов».
  - В `tests/test_round9_audit.py` нет тестов на `HOST_MCP_MODE=none` без `archcore` в `PATH`, на экранирование/мерж TOML и на доработки A12 в `web-legacy-scan.py` (при этом константа `SCAN = KIT / "template/tools/web-legacy-scan.py"` на строке 11 объявлена, но нигде не используется).
- **Воспроизведение:**
  ```bash
  grep -rnE 'claude|gemini|generic|merge-toml|HOST_AGENTS_FILE|HOST_RULE_FRONTMATTER|HOST_DOC_ROOT_CANDIDATES' tests/
  # → пустой вывод (0 совпадений)
  ```
- **Почему важно:** Именно отсутствие тестов на новый функционал `7845d70` позволило `B01`, `B02` и `B05` пройти `make test` (`128 OK`) незамеченными.
- **Рекомендация:** Считывать список хостов в тестах динамически из `template/hosts/hosts.conf` (чтобы новый хост не выпадал из регрессий); добавить тесты на `claude`/`gemini`/`generic`, `merge-toml` (валидация через `tomllib`, спецсимволы, дубликат `[mcp_servers.archcore]`, маркеры), `apply_rule_frontmatter` (включая профильное правило), `HOST_MCP_MODE=none` без `archcore` и все кейсы `web-legacy-scan.py` (A12/`B05`).

---

### B04 [FIX] — Ошибки нового парсера `# Meta` в `template/tools/sdd_audit.py` (молчаливое принятие битого значения, парсинг внутри HTML-комментария и игнорирование `type: trace`)

- **Где:** `template/tools/sdd_audit.py:161-186`, `template/tools/sdd_audit.py:229`.
- **Что не так:**
  1. **Молчаливое проглатывание синтаксической ошибки (`sdd_audit.py:182-185`):** при ошибке `frontmatter_value(val)` (например `id: "unterminated`) исключение `ValueError` перехватывается и подставляется сырая строка `val.strip()`, после чего инструмент завершается с `rc=0`. Это нарушает контракт `template/tools/README.md:25-27` и `DECISIONS.md:283-284` (битые метаданные → код `2` без частичного отчёта).
  2. **Чтение закомментированных строк (`sdd_audit.py:175`):** проверка `line.startswith("<!--") or line.endswith("-->")` пропускает только первую и последнюю строки многострочного комментария `<!-- ... -->`. Внутренние строки комментария внутри `# Meta` (а шаблон `SPEC.tmpl.md:8-9` прямо размещает многострочный HTML-комментарий внутри `# Meta`) разбираются как реальные поля `key: value` и способны перезаписать `id`/`lifecycle`.
  3. **Игнорирование `type: trace` / `relations` в `# Meta` (`sdd_audit.py:229`):** строка проверяет только `fm.get("type") in ("trace", "relations")` и не проверяет `meta.get("type")`, хотя Archcore MCP удаляет `type:` из YAML-шапки.
- **Воспроизведение:**
  ```bash
  # 1) Битая кавычка в # Meta → rc=0 вместо rc=2
  # docs/bad-meta.md: "---\ntitle: Bad Meta\nstatus: draft\n---\n# Meta\nid: \"unterminated\nlifecycle: review\n"
  python3 template/tools/sdd_audit.py --repo /tmp/sdd-edge --docs-root docs --trace --metrics --json
  # → exit=0 (ожидался exit=2)

  # 2) Многострочный HTML-комментарий в # Meta перезаписывает id и lifecycle
  # docs/s.md:
  #   # Meta
  #   id: SPEC-REAL
  #   lifecycle: review
  #   <!--
  #   id: COMMENTED-OUT
  #   lifecycle: superseded
  #   -->
  # → orphan_requirements: ["COMMENTED-OUT/R-001"], by_lifecycle: {"superseded": 1}

  # 3) type: trace в # Meta не распознаётся
  # docs/links.md с "# Meta\ntype: trace\nmodule.x implements SPEC-1/R-001\n..."
  # → edges: 0, trace_completeness: 0.0
  ```
- **Почему важно:** Перевод метаданных спецификаций в `# Meta` — основной способ работы с `archcore v0.15.9`, поэтому `parse_meta` обязан соблюдать те же инварианты строгости, что и `parse_frontmatter`.
- **Рекомендация:** Отслеживать состояние `in_comment` для `<!-- ... -->` в `parse_meta`; не перехватывать `ValueError` молча для известных ключей метаданных (`id`, `status`, `lifecycle`, `type`) — поднимать `ValueError` с путём файла для `exit=2`; в строке 229 проверять `(fm.get("type") or meta.get("type")) in ("trace", "relations")`.

---

### B05 [FIX] — Остаточные дефекты `template/tools/web-legacy-scan.py` (обход политики симлинков через родителя `--path`, ложные срабатывания JS/CSS по HTML-прозе и искажение `by_category`)

- **Где:** `template/tools/web-legacy-scan.py:62-64, 93-102, 110-123, 126-134, 179-181`; `template/tools/README.md:69-71`.
- **Что не так:**
  1. **Обход запрета симлинков в `--path` (`web-legacy-scan.py:112-114`):** `candidate.is_symlink()` проверяет только конечный компонент пути. Если передать `--path in_link/in.js`, где `in_link` — внутренний симлинк-каталог на `real_sub`, проверка не срабатывает, `candidate.resolve()` разворачивает симлинк и сканирует файл (`rc=0`), что противоречит `template/tools/README.md:69-70` («симлинки не разворачиваются — как при обходе дерева, так и для явного `--path`»).
  2. **Ложные срабатывания JS/CSS по обычной HTML-прозе и тройной счёт в `by_category` (`web-legacy-scan.py:63-64, 126-134, 179-181`):** `EXT_CATEGORIES` назначает `.html`/`.htm` кортеж `("html", "js", "css")`, поэтому все JS/CSS-регулярные выражения прогоняются по всему тексту HTML, а не только внутри `<script>`/`<style>`. Это противоречит `template/tools/README.md:71` («сканируются и по встроенным в них JS/CSS-блокам») и даёт ложные срабатывания на обычном тексте (`<p>Do not use var x = 1 ...</p>`), а `by_category` увеличивает все 3 счётчика на 1 файл (`files: 1`, `by_category: {"js": 1, "html": 1, "css": 1}`).
  3. **Несогласованная обработка FIFO (`web-legacy-scan.py:93-102` vs `163`):** явный `--path src/pipe.js` попадает в `inconclusive` (`rc=0`, без зависания), а FIFO внутри обходимого каталога молча пропускается без попадания в `inconclusive`.
- **Воспроизведение:**
  ```bash
  # 1) Обход симлинка через родительский компонент
  mkdir -p /tmp/wls-edge/real_sub && printf 'var b = 2;\n' > /tmp/wls-edge/real_sub/in.js
  ln -s /tmp/wls-edge/real_sub /tmp/wls-edge/in_link
  python3 template/tools/web-legacy-scan.py --repo /tmp/wls-edge --path in_link/in.js --json
  # → rc=0, scanned.files=1, findings=[{"path": "real_sub/in.js", "rule": "legacy-var", ...}]

  # 2) Ложные срабатывания на HTML-прозе и сумма by_category=3 при files=1
  # src/page.html: <p>Do not use var x = 1 in prose, nor window.event or -webkit-transition: all.</p>
  python3 template/tools/web-legacy-scan.py --repo /tmp/wls-edge --path src/page.html --json
  # → scanned: {"files": 1, "by_category": {"js": 1, "html": 1, "css": 1}},
  #   rules_matched: ["legacy-var", "legacy-vendor-prefix", "legacy-window-event"]
  ```
- **Почему важно:** Обещанная в документации политика симлинков не выполняется на составных путях, а HTML-страницы с текстом (документация, статьи, UI-текст) будут массово генерировать шумные ложные срабатывания `legacy-var` / `legacy-vendor-prefix`.
- **Рекомендация:** В `resolve_paths()` проверять `is_symlink()` на каждом префиксе относительного пути от `repo` до `candidate` (как в `bootstrap.sh:391-395`). Для `.html`/`.htm` (и при желании `.vue`/`.svelte`) применять `js`-правила только внутри `<script>...</script>`, а `css`-правила — внутри `<style>...</style>` (или явно задокументировать ограничение line-by-line regex и считать `by_category` по основной категории расширения).

---

### B06 [FIX] — Незакрытые расхождения в канонической спеке `.archcore/web/`, операционной методичке, `DECISIONS.md`, `ONBOARDING.md` и курсе (остатки `A03`, `A04`, `A10`, `A11`)

- **Где:**
  - `.archcore/web/web-modern-web-guidance-integration.spec.md:1-61`
  - `METHODOLOGY.md:79-80`, `METHODOLOGY.md:211`
  - `CHECKLIST.md:50`
  - `ONBOARDING.md:17`, `ONBOARDING.md:136`, `template/skill/ai-sdlc-bootstrap/SKILL.md:29`
  - `DECISIONS.md:180` (D-k15), `DECISIONS.md:195` (D-k16)
  - `docs/course/00-orientation/README.md:81`, `docs/course/02-workflow/lab.md:108`, `docs/course/03-spec-trace/README.md:39,77`, `docs/course/03-spec-trace/quiz.md:33`, `docs/course/cheat-sheet.md:129`
- **Что не так:**
  1. **Каноническая спека MWG не приведена к собственному формату kit (остаток `A03`):** `.archcore/web/web-modern-web-guidance-integration.spec.md` не менялся в `7845d70`: остаётся `status: draft`, отсутствуют `# Meta` (`id:`/`lifecycle:`) и `# Trace links`; `archcore check` выдаёт `draft_cited_by_code` (`DECISIONS.md`, count=2).
  2. **Пропущен `convergence` и `merge-toml` (остаток `A10`):** `METHODOLOGY.md:79-80` всё ещё описывает цепочку `standard`/`complex` как `... → tdd/debug → review → ship` без `convergence`; `CHECKLIST.md:50` — `design → approval spec → plan → approval plan → tdd → review → ship` (пропущены и Goldfish-ревью, и `convergence`); `METHODOLOGY.md:211` перечисляет режимы MCP `merge-json/write-file/none` без `merge-toml`.
  3. **Устаревшие контракты Archcore и списка хостов (остаток `A04`/`A11`):**
     - `DECISIONS.md:195`, `docs/course/00-orientation/README.md:81`, `docs/course/03-spec-trace/README.md:77` по-прежнему пишут, что `lifecycle:` фиксируется «в шапке документа» (а не в `# Meta`).
     - `docs/course/cheat-sheet.md:129`, `docs/course/02-workflow/lab.md:108`, `docs/course/03-spec-trace/README.md:39`, `docs/course/03-spec-trace/quiz.md:33` по-прежнему указывают для `EVIDENCE.md` тип `research` вместо `evidence`.
     - `ONBOARDING.md:17` и `template/skill/ai-sdlc-bootstrap/SKILL.md:29` требуют `archcore --version` безусловно (противоречит `README.md:171-172` и `DECISIONS.md:29` для `HOST_MCP_MODE=none`), а `ONBOARDING.md:136` не перечисляет `tools/web-legacy-scan.py` в составе устанавливаемых файлов.
     - `DECISIONS.md:180` (D-k15) всё ещё перечисляет 4 хоста (`trae`, `codex`, `opencode`, `pi`) и не фиксирует `claude`/`gemini`/`generic`, `merge-toml` и новые ключи адаптера (`HOST_AGENTS_FILE`, `HOST_RULE_FRONTMATTER`, `HOST_DOC_ROOT_CANDIDATES`), а решения раунда 9 не оформлены новой записью `D-k35`.
- **Воспроизведение:** Подтверждено прямым чтением указанных строк и выводом `archcore check` в разделе 1.
- **Почему важно:** Оператор и хост-агент, следующие `ONBOARDING.md`, `METHODOLOGY.md`, `CHECKLIST.md` или `docs/course/`, получают противоречивые инструкции по `lifecycle:`, типу `evidence`, обязательному `archcore` и стадии `convergence`.
- **Рекомендация:** Обновить `.archcore/web/web-modern-web-guidance-integration.spec.md` через Archcore MCP (согласовать статус `accepted`, добавить `# Meta` и `# Trace links`); синхронизировать перечисленные строки в `METHODOLOGY.md`, `CHECKLIST.md`, `ONBOARDING.md`, `SKILL.md`, курсе и зафиксировать итоги раунда 9 в `DECISIONS.md` (`D-k35` + пометки обновления в D-k15/D-k16).

---

### B07 [FIX] — Поломка идемпотентности `--host gemini --profile algoinsight` с реальным `graphify 0.9.121` и несогласованность `AGENTS.md` / `HOST_DOC_ROOT_CANDIDATES`

- **Где:** `bootstrap.sh:549, 668-675`, `template/agents-sdlc-block.md:24`, `template/rules/sdlc-core.md:20`, `template/hosts/trae/host.conf`, `ONBOARDING.md:89-91`, `CHECKLIST.md:18-21`.
- **Что не так:**
  1. **Нарушение идемпотентности `--host gemini --profile algoinsight`:** при первом apply `bootstrap.sh` пишет `.gemini/settings.json` с завершающим `\n`, затем `graphify install --platform gemini --project` (версия `0.9.121`) создаёт `.gemini/settings.json.graphify-bak` и переписывает `.gemini/settings.json` без завершающего `\n`. При повторном apply `bootstrap.sh` снова добавляет `\n`, а `bootstrap.sh:673` безусловно вызывает `graphify install` повторно — в итоге `.gemini/settings.json.graphify-bak` изменяется и `git status --porcelain` не пуст (` M .gemini/settings.json.graphify-bak`).
  2. **Литерал `AGENTS.md` в управляемых файлах `CLAUDE.md` и `GEMINI.md`:** `template/agents-sdlc-block.md:24` и `template/rules/sdlc-core.md:20` по-прежнему указывают в пункте 3 иерархии источников истины литеральное `` `AGENTS.md` ``, хотя на `--host claude` и `--host gemini` блок записывается в `CLAUDE.md` / `GEMINI.md` (а на строке 105 `agents-sdlc-block.md` уже заменён на нейтральное «управляемого блока файла инструкций»).
  3. **Неявная смена поведения `HOST_DOC_ROOT_CANDIDATES` для `trae`:** в `template/hosts/trae/host.conf` ключ `HOST_DOC_ROOT_CANDIDATES` не задан, поэтому `bootstrap.sh:165-166` использует только `docs/spec docs` и больше не находит `.trae/specs` даже при `--host trae`. При этом `ONBOARDING.md:89-91` и `CHECKLIST.md:18-21` всё ещё предупреждают о ложном дрейфе от «хостового каталога спек» в авто-детекте адаптера.
- **Воспроизведение:**
  ```bash
  # 1) Нарушение идемпотентности gemini + algoinsight с реальным graphify 0.9.121
  d=/tmp/gr-idem-gemini; mkdir -p "$d" && git -C "$d" init -q
  ./bootstrap.sh --repo "$d" --host gemini --profile algoinsight
  git -C "$d" add -A && git -C "$d" -c user.email=a@b -c user.name=a commit -qm base
  ./bootstrap.sh --repo "$d" --host gemini --profile algoinsight
  git -C "$d" status --porcelain
  # →  M .gemini/settings.json.graphify-bak

  # 2) --host trae игнорирует .trae/specs
  mkdir -p /tmp/trae-specs/.trae/specs /tmp/trae-specs/docs && git -C /tmp/trae-specs init -q
  ./bootstrap.sh --repo /tmp/trae-specs --host trae --dry-run | grep DOC_ROOT
  # → DOC_ROOT:     docs
  ```
- **Почему важно:** Повторный apply с `--profile algoinsight` на `gemini` нарушает идемпотентность рабочего дерева; несогласованные ссылки на `AGENTS.md` и `.trae/specs` вводят агентов и операторов в заблуждение.
- **Рекомендация:**
  - В `bootstrap.sh:668-675` не перезапускать `graphify install`, если его целевой skill/hook уже установлен, либо документировать `.gemini/settings.json.graphify-bak` и нормализовать сравнение JSON без ложного `updated` из-за завершающего перевода строки (или сравнивать через `json.loads` до перезаписи `merge-json` при неизменных данных).
  - В `template/agents-sdlc-block.md:24` и `template/rules/sdlc-core.md:20` заменить жёсткое `AGENTS.md` на нейтральное «корневой файл инструкций (`AGENTS.md`/`CLAUDE.md`/`GEMINI.md`)» или ввести зарегистрированный токен `{{AGENTS_FILE}}`.
  - Явно решить и задокументировать судьбу `.trae/specs`: либо вернуть `HOST_DOC_ROOT_CANDIDATES=.trae/specs docs/spec docs` в `template/hosts/trae/host.conf`, либо убрать предупреждение про «хостовый каталог спек» из `ONBOARDING.md`/`CHECKLIST.md` и зафиксировать отказ в `DECISIONS.md`.

---

### B08 [NIT] — Мёртвая константа в тестах и неполное описание допустимых значений `status` в Archcore

- **Где:** `tests/test_round9_audit.py:11`, `template/spec-package/README.md:49-50`, `template/spec-package/SPEC.tmpl.md:3`, `METHODOLOGY.md:237`, `bootstrap.sh:12`.
- **Что не так:**
  - В `tests/test_round9_audit.py:11` объявлена неиспользуемая константа `SCAN = KIT / "template/tools/web-legacy-scan.py"`.
  - В `template/spec-package/README.md:49-50` и `SPEC.tmpl.md:3` указана грубая шкала Archcore `draft`/`accepted` (с пометкой «*сверить с фактической версией*»), хотя фактическая схема `archcore v0.15.9` MCP (`create_document.status.enum`) принимает три значения: `["draft", "accepted", "rejected"]`.
  - Комментарий `bootstrap.sh:12` по-прежнему упоминает только `AGENTS.md` вместо `HOST_AGENTS_FILE`.
- **Воспроизведение:** Подтверждено `tools/list` реального `archcore mcp` (`v0.15.9`) в разделе 1 и чтением `tests/test_round9_audit.py:11`.
- **Почему важно:** Мелкие неточности снижают доверие к автотестам и спекам.
- **Рекомендация:** Задействовать `SCAN` в тестах `B03`/`B05`; обновить перечисление статусов Archcore на `draft`/`accepted`/`rejected` и убрать устаревший комментарий в `bootstrap.sh:12`.

---

## 4. Универсальность для разных агентов разработки

Коммит `7845d70` сделал существенный шаг к реальной агент-агностичности: из ядра убраны `praxis-*`, добавлены `HOST_AGENTS_FILE`, `HOST_RULE_FRONTMATTER`, `HOST_DOC_ROOT_CANDIDATES`, отвязано требование `archcore` для `HOST_MCP_MODE=none` (`pi`, `generic`), а адаптеры `claude`, `gemini` и `opencode` прошли проверку совместимости с реальным `archcore init --agent` (`claude-code`, `gemini-cli`, `opencode`) без потери hooks и существующих ключей.

Тем не менее заявлять полную готовность всех 7 адаптеров пока рано — три конкретных адаптера имеют воспроизведённые дефекты, а все 3 новых адаптера не покрыты автотестами:

| Агент (хост) | Статус в kit | Совместимость с `archcore init --agent` | Повторный apply (`--profile algoinsight` + `graphify 0.9.121`) | Текущие проблемы |
|---|---|---|---|---|
| **TRAE** (`trae`) | `reference` | — (через `.trae/mcp.json`) | OK (`dirty=[]`) | `HOST_DOC_ROOT_CANDIDATES` не задан (больше не видит `.trae/specs`, рассинхрон с `ONBOARDING.md`/`CHECKLIST.md`, см. `B07`). |
| **Codex** (`codex`) | `verify` | **СЛОМАНО** (`archcore init --agent codex-cli` + `bootstrap.sh --host codex` → дубликат `[mcp_servers.archcore]`, невалидный TOML) | OK (`dirty=[]`, но `.agents/skills/egm-review` и `.codex/skills/graphify` в разных корнях) | **`B01` [BLOCK]:** неэкранированный TOML, дубликат секции, захват top-level ключей, инъекция `# ai-sdlc-toolkit:end`. |
| **Claude Code** (`claude`) | `verify` | **OK** (`.mcp.json` сливается чисто) | OK (`dirty=[]`) | **`B02`:** пустой `paths:` в `.claude/rules/*.md`, пропуск `apply_rule_frontmatter` для профильных правил; `CLAUDE.md` ссылается на `AGENTS.md` (`B07`); 0 автотестов (`B03`). |
| **opencode** (`opencode`) | `verify` | **OK** (`opencode.json` сливается чисто, `instructions` защищён) | OK (`dirty=[]`) | JSONC в пользовательском `opencode.json` требует ручной очистки комментариев (задокументировано fail-first — допустимо). |
| **Gemini CLI** (`gemini`) | `verify` | **OK** (`.gemini/settings.json` сливается чисто, сохраняя `hooks`) | **Нарушена идемпотентность** (`dirty=[ M .gemini/settings.json.graphify-bak]`, `B07`) | `GEMINI.md` ссылается на `AGENTS.md` (`B07`); 0 автотестов (`B03`). |
| **pi agent** (`pi`) | `verify` | `HOST_MCP_MODE=none` (работает без `archcore` в `PATH`) | OK (`dirty=[]`) | MCP-формат не подтверждён (честно помечено `verify`). |
| **generic** (`generic`) | `verify` | `HOST_MCP_MODE=none` (работает без `archcore` в `PATH`) | Fail-first (`rc=1`, нет `HOST_GRAPHIFY_PLATFORM` — корректно) | 0 автотестов (`B03`). |

---

## 5. Риски и слепые зоны

- **Живые сессии хост-агентов (`[V]`):** не проверялись живые клиенты TRAE, Codex, Claude Code, opencode, Gemini CLI и pi agent — в частности, фактическая загрузка `.claude/rules/*.md` с пустым `paths:`, загрузка `.ai-sdlc/rules/*.md` в Codex/Gemini (где нет аналога `instructions` в конфиге и правила подхватываются только косвенно из `AGENTS.md`/`GEMINI.md`), а также работа изолированных субагентов для `egm-review`.
- **Нативный Windows `bootstrap.sh` (Git Bash / MSYS2):** в раунде 2 проверялись POSIX-среда Linux (`ai-sdlc-audit:local`) и нативный Windows для Python-инструментов (`sdd_audit.py`, `web-legacy-scan.py`); полный прогон `bootstrap.sh` под Windows Git Bash на реальных путях `C:\...` не выполнялся (хотя поломка TOML на обратных слэшах воспроизведена через `tomllib` напрямую).
- **Фаза 3 (хуки):** запрет прямого file-write в `.archcore/` со стороны kit остаётся промпт-правилом, хотя реальный `archcore init --agent gemini-cli` / `codex-cli` уже устанавливает собственные pre/post-tool хуки (взаимодействие этих хуков с `bootstrap.sh` стоит проверить отдельно в Фазе 3).

---

## 6. Приоритетный порядок исправлений

1. **`B01` [BLOCK]** — Починить `merge-toml` (`bootstrap.sh:550-565`): экранирование TOML-строк, валидация входного и итогового TOML через `tomllib`, обработка конфликта `[mcp_servers.archcore]` (в т.ч. после `archcore init --agent codex-cli`), защита от захвата top-level ключей и строгий построчный матчинг маркеров `TOML_START`/`TOML_END`.
2. **`B02` [FIX]** — Исправить `apply_rule_frontmatter` для `claude` (убирать пустой `paths:`) и вызывать `apply_rule_frontmatter` для новых профильных правил (`bootstrap.sh:483-489`).
3. **`B03` [FIX]** — Перевести тесты хостов на динамическое чтение `template/hosts/hosts.conf` и добавить регрессии на `claude`, `gemini`, `generic`, `merge-toml`, `apply_rule_frontmatter`, `HOST_MCP_MODE=none` без `archcore` и все правки `web-legacy-scan.py`.
4. **`B04` [FIX]** — Починить `parse_meta` и `type: trace` в `template/tools/sdd_audit.py` (многострочные `<!-- ... -->`, строгий fail-first `exit=2` на битых метаданных, поддержка `meta.get("type")`).
5. **`B05` [FIX]** — Починить `template/tools/web-legacy-scan.py`: проверка каждого префикса пути на симлинк в `resolve_paths()`, ограничение JS/CSS-скана в `.html`/`.htm` реальными блоками `<script>`/`<style>` (и корректный `by_category`), единообразная фиксация FIFO в `inconclusive`.
6. **`B07` [FIX]** — Устранить дрейф `.gemini/settings.json.graphify-bak` при повторном `--host gemini --profile algoinsight`, убрать жёсткий литерал `AGENTS.md` внутри `CLAUDE.md`/`GEMINI.md` и синхронизировать поведение/документацию `HOST_DOC_ROOT_CANDIDATES` для `trae`.
7. **`B06` [FIX]** — Обновить `.archcore/web/web-modern-web-guidance-integration.spec.md` через Archcore MCP и дозакрыть расхождения в `METHODOLOGY.md`, `CHECKLIST.md`, `ONBOARDING.md`, `DECISIONS.md` (`D-k35`), `SKILL.md` и курсе.
8. **`B08` [NIT]** — Задействовать/удалить `SCAN` в `tests/test_round9_audit.py:11`, уточнить 3 статуса Archcore (`draft`/`accepted`/`rejected`) и поправить комментарий `bootstrap.sh:12`.
