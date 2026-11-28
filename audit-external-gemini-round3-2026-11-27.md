# Внешний аудит kit `ai-sdlc` (раунд 3 — проверка доработок `7845d70 → 6d6f8fe`)

Дата: 2026-11-27. Объект: ai-sdlc @ `6d6f8fe867d65a4e2847d992a6668586c3a3f5e4` (`4e84c6d` — закрытие `B01–B08` раунда 2; `6d6f8fe` — закрытие `A01–A04` самоаудита; дельта к `7845d70`: 2 коммита, 30 файлов, `+1151 / -111`).

## 1. Резюме

**Вердикт: `0 BLOCK`, `4 FIX`, `1 NIT`. Блокирующих находок нет.**

Критическая регрессия `B01` (`HOST_MCP_MODE=merge-toml` для `--host codex`) закрыта полностью и подтверждена на Python 3.14.7 с реальным `tomllib` и `archcore v0.15.9`; полностью закрыты также `B02`, `B06` (включая перевод MWG-спеки в `accepted` и снятие `draft_cited_by_code` в `archcore check`) и `B08`. Все 5 жёстких инвариантов ядра подтверждены, `make verify` и `make lint` (реальный `ShellCheck 0.10.0`) зелёные, а повторный `--profile algoinsight` с реальным `graphify 0.9.121` идемпотентен на всех 6 поддерживаемых хостах (включая `gemini`). Остались 4 небольших `FIX`: падение `make test` (3 ошибки в `NoMcpHostTests`), когда `python3` и `archcore` лежат в одном каталоге `PATH` (`/usr/local/bin`); регрессия обхода симлинков и пропуск однострочного `<script>var ...;</script>` в `web-legacy-scan.py`; ложный пропуск первичной установки `graphify` при слове `graphify` в пути репозитория; отсутствие пути файла в ошибке `parse_meta`, уязвимость `re.sub` к `<!--` в code block и отсутствие тестов на `B04`.

### Верификация закрытия `B01`–`B08` раунда 2

| Раунд 2 | Статус в `6d6f8fe` | Факт проверки |
|---|---|---|
| `B01` [BLOCK] | **Закрыто полностью** | На Python 3.14.7 (`tomllib`): экранирование `"`/`\` (`C:\Users\dev\repo` + CRLF) валидно; `archcore init --agent codex-cli`, inline-таблица `[mcp_servers]\narchcore = {...}` и `[mcp_servers."archcore"]` отвергаются fail-first (`rc=1`, файл не изменён); top-level ключ после блока отвергается; `# ai-sdlc-toolkit:end` в `REPO_PATH` идемпотентен. |
| `B02` [FIX] | **Закрыто полностью** | `.claude/rules/sdlc-core.md` и `sdlc-gates.md` опускают пустой `paths:`; профильные правила без базы проходят `apply_rule_frontmatter` на `claude` и `codex`. |
| `B03` [FIX] | **Частично** (`C01`, `C04`) | Динамический `all_hosts()`/`host_conf()` и `test_round10_audit.py` добавлены (146 тестов, 0 skip на Python 3.14.7). Но `env_without_archcore()` ломает `make test` при общем каталоге `python3`+`archcore` (`C01`), а тестов на `B04` нет (`C04`). |
| `B04` [FIX] | **Частично** (`C04`) | Многострочный `<!-- ... -->` в `# Meta`, `exit=2` на `META_STRICT_KEYS` и `type: trace` в `# Meta` работают. Но ошибка `parse_meta` печатается без пути файла, `re.sub` по сырому тексту уязвим к `<!--` в code block до `# Meta`, и нет автотестов (`C04`). |
| `B05` [FIX] | **Частично** (`C02`) | Относительный `--path in_link/in.js`, HTML-проза, `by_category` и FIFO (в дереве и по `--path`) исправлены. Но внесена регрессия обхода симлинков при `relative is None` и пропуск `<script>var ...;</script>` (`C02`). |
| `B06` [FIX] | **Закрыто полностью** | `.archcore/web/web-modern-web-guidance-integration.spec.md` переведён в `accepted` с `# Meta` и `# Trace links` (`draft_cited_by_code` снят); `METHODOLOGY.md`, `CHECKLIST.md`, `ONBOARDING.md`, `SKILL.md`, `DECISIONS.md` (D-k15/D-k16/D-k35) и курс синхронизированы; 0 битых относительных ссылок. |
| `B07` [FIX] | **Частично** (`C03`) | Повторный `--host gemini --profile algoinsight` идемпотентен (`dirty=[]`); `AGENTS.md` заменён на нейтральную формулировку; `trae/host.conf` задаёт `HOST_DOC_ROOT_CANDIDATES=.trae/specs docs/spec docs`. Но новый `graphify`-guard ошибочно пропускает установку, если путь репо содержит `graphify`, и не видит `.codex/skills/graphify` (`C03`). |
| `B08` [NIT] | **Закрыто полностью** | Константа `SCAN` удалена из `test_round9_audit.py`; шкала `draft`/`accepted`/`rejected` и комментарий `bootstrap.sh:12` обновлены. |

## 2. Повторная проверка заявленных инвариантов

- **Ядро host-agnostic и zero-dependency (только `python3` stdlib, без ключей и сети) — подтверждён.** `bootstrap.sh` и `template/tools/*.py` используют только stdlib (`tomllib` — stdlib Python ≥3.11 с опциональной деградацией), сетевых вызовов нет; все 7 хостов обслуживаются единым ядром.
- **Инструменты read-only — подтверждён.** `template/tools/sdd_audit.py` и `template/tools/web-legacy-scan.py` только читают файлы и выводят отчёт.
- **Контракт токенов — подтверждён.** `UNKNOWN_TOKENS={}`; все `{{TOKEN}}` в `template/` объявлены в `tests/test_round6_audit.py::TokenContractTests.declared` и `TOKENS` в `bootstrap.sh:335-349`.
- **Идемпотентность (`make verify`) — подтверждён.** `make verify` (`OK: dry-run чист`, `OK: идемпотентно`); повторный apply на чистых песочницах по всем 7 хостам (`trae`, `codex`, `opencode`, `pi`, `claude`, `gemini`, `generic`) и повторный `--profile algoinsight` с реальным `graphify 0.9.121` по всем 6 граф-хостам оставляют `git status --porcelain` пустым.
- **Границы обязательных ресурсов (`required_groups`, fail-first без traceback) — подтверждён.** Проверено регрессионным сьютом и `bootstrap.sh:270-285`.

## 3. Новые находки

### C01. `NoMcpHostTests.env_without_archcore` роняет `make test` (3 падения), когда `python3` и `archcore` находятся в одном каталоге `PATH`
Вердикт: FIX
Серьёзность: major
Где: `tests/test_round10_audit.py:171-174`
Воспроизведение: В чистом Linux-контейнере `ai-sdlc-audit:local` (`python:3.14.7-slim`, где и `python3`, и `archcore` установлены в `/usr/local/bin` — та же раскладка, что в Homebrew `/opt/homebrew/bin` или `/usr/local/bin` на macOS и в CI):
```bash
make test
# → FAIL: test_mcp_hosts_require_archcore
#   AssertionError: 'archcore' not found in 'Ошибка: требуется python3.\n'
# → FAIL: test_none_mode_hosts_run_without_archcore (host='pi')
#   AssertionError: 1 != 0 : Ошибка: требуется python3.
# → FAIL: test_none_mode_hosts_run_without_archcore (host='generic')
#   AssertionError: 1 != 0 : Ошибка: требуется python3.
# Ran 146 tests in 14.907s — FAILED (failures=3), exit=2
```
Причина: `env_without_archcore()` вырезает из `PATH` целиком весь каталог `/usr/local/bin` из-за наличия `/usr/local/bin/archcore`, одновременно удаляя `python3`. При выносе симлинка `python3` в отдельный каталог без `archcore` (`PATH="/tmp/only-py:/usr/bin:/bin" make test`) все 146 тестов проходят без единого skip (`Ran 146 tests in 15.673s — OK`).
Рекомендация: В `env_without_archcore()` создать временный каталог (напр. `self.base / "no-archcore-bin"`), положить туда симлинк `python3 -> sys.executable` (и `git`, если он в том же каталоге), и добавить его в начало отфильтрованного `PATH` — тест перестанет зависеть от раскладки системных бинарников.

### C02. Регрессия обхода политики симлинков в `web-legacy-scan.py` и пропуск однострочного `<script>var ...;</script>`
Вердикт: FIX
Серьёзность: major
Где: `template/tools/web-legacy-scan.py:35, 119-129, 162-173`
Воспроизведение:
1. В `resolve_paths()` проверка `is_symlink()` теперь выполняется только внутри `if relative is not None:` (`candidate.relative_to(repo)`). Если `candidate` не лежит лексически под `repo.resolve()`, проверка полностью пропускается, а `candidate.resolve()` разворачивает симлинк внутрь репозитория:
```bash
# 1a) Внешний симлинк, указывающий внутрь репозитория (в 7845d70 отвергался, в 6d6f8fe — регрессия)
ln -s /tmp/wls-d/real_sub/in.js /tmp/wls-ext-link
python3 template/tools/web-legacy-scan.py --repo /tmp/wls-d --path /tmp/wls-ext-link --json
# → rc=0 (ожидался exit=2), findings=[{"path": "real_sub/in.js", "line": 1, "rule": "legacy-var", ...}]

# 1b) --repo передан через симлинк-алиас (как /tmp → /private/tmp на macOS) + абсолютный --path через симлинк
ln -s /tmp/wls-d /tmp/wls-alias
python3 template/tools/web-legacy-scan.py --repo /tmp/wls-alias --path /tmp/wls-alias/in_link/in.js --json
# → rc=0 (ожидался exit=2), findings=[{"path": "real_sub/in.js", "line": 1, "rule": "legacy-var", ...}]
```
2. Правило `legacy-var` (`(?:^|[;{}\s])var\s+[A-Za-z_$]`) не допускает `>` перед `var`, поэтому однострочный inline-скрипт `<script>var realJs = 1;</script>` в HTML не обнаруживается:
```bash
# test.html содержит: <script>var realJs = 1;</script> и <style>.x { -webkit-transform: none; }</style>
python3 template/tools/web-legacy-scan.py --repo /tmp/wls-d --path test.html --json
# → findings содержит только legacy-vendor-prefix (строка 4); legacy-var на строке 2 пропущен
```
Рекомендация: В `resolve_paths()` всегда проверять `candidate.is_symlink()` до `resolve()`, а для абсолютного пути соотносить его и с неразрешённым `Path(args.repo)` (проверяя каждый компонент после корня репозитория на `is_symlink()`). В `scan_text()` для строки с `<script...>` сканировать фрагмент после `>` (или включить `>` в разрешённый префикс перед `var` внутри `<script>`).

### C03. Ложный пропуск первичной установки `graphify` при «graphify» в пути репозитория и промах guard для `--host codex`
Вердикт: FIX
Серьёзность: minor
Где: `bootstrap.sh:782-794`
Воспроизведение:
1. `grep -qi graphify "$REPO/$HOST_MCP_REL"` (`bootstrap.sh:788`) срабатывает на путь целевого репозитория внутри `--project` в MCP-конфиге:
```bash
d=/tmp/my-graphify-app; mkdir -p "$d" && git -C "$d" init -q
./bootstrap.sh --repo "$d" --host trae --profile algoinsight
# → graphify install: пропущен (уже установлен для trae).
test -d "$d/.trae/skills/graphify" && echo YES || echo NO
# → NO (graphify вообще не был установлен на первом apply)
```
2. Для `--host codex` `HOST_SKILLS_DIR=.agents/skills`, тогда как реальный `graphify 0.9.121` ставит skill в `.codex/skills/graphify` и не меняет `.codex/config.toml`; при повторном apply guard не находит footprint и запускает `graphify install` заново (`graphify install: секция ## graphify обновлена.` вместо `пропущен`).
Рекомендация: Не искать `graphify` простым `grep -qi` по всему MCP-конфигу (где лежит `REPO_PATH`); проверять целевые артефакты установки (`$REPO/$HOST_SKILLS_REL/graphify`, `$REPO/.codex/skills/graphify`, `$REPO/.opencode/plugins/graphify.js`, `$REPO/$HOST_MCP_REL.graphify-bak` или ключ `graphify` в секции `hooks` JSON).

### C04. `sdd_audit.py`: ошибка `parse_meta` не включает путь файла, `re.sub` уязвим к `<!--` в code block до `# Meta` и нет тестов на `B04`
Вердикт: FIX
Серьёзность: minor
Где: `template/tools/sdd_audit.py:174, 231`; `tests/test_round10_audit.py`
Воспроизведение:
1. В `collect()` строка 231 вызывает `meta = parse_meta(text)` без обёртки с `{path}` (в отличие от `parse_frontmatter` на строках 227-230):
```bash
# docs/bad-meta.md содержит: # Meta\nid: "unterminated\n
python3 template/tools/sdd_audit.py --repo /tmp/sdd-c1 --docs-root docs --trace --metrics --json
# → rc=2, stderr: Ошибка: Некорректное значение поля 'id': '"unterminated'
# (путь docs/bad-meta.md отсутствует, вопреки template/tools/README.md:26-27)
```
2. Строка `text = re.sub(r"<!--.*?-->", "", text, flags=re.S)` выполняется до `content_lines()`, поэтому незакрытый `<!--` внутри fenced code block (```` ```html ````) до `# Meta` в паре со штатным комментарием внутри `# Meta` молча уничтожает всю секцию `# Meta`:
```bash
# docs/code-comment.md: ```html\n<!-- unclosed example tag\n```\n# Meta\nid: SPEC-SURVIVE\nlifecycle: approved\n<!-- real comment -->\n## R-001\n
python3 template/tools/sdd_audit.py --repo /tmp/sdd-c3 --docs-root docs --trace --metrics --json
# → rc=0, orphan_requirements: ["docs/code-comment.md/R-001"], by_lifecycle: {"<none>": 1}
```
3. В `tests/test_round10_audit.py` (и остальных `tests/*.py`) отсутствуют регрессионные тесты на доработки `B04` (`parse_meta` с многострочным комментарием, `exit=2` на битых `META_STRICT_KEYS`, `type: trace` в `# Meta`).
Рекомендация: В `collect()` обернуть `parse_meta(text)` в `try/except ValueError` с `{path}`; вырезать `<!-- ... -->` только из не-fenced контента (напр. собирая строки секции `# Meta` из `content_lines(text)` и вырезая комментарии уже по этой секции, либо отслеживая fence при вырезании); добавить регрессионные тесты `B04` в `tests/test_round10_audit.py`.

### C05. Хронологическая неточность счётчика тестов в `CHANGELOG.md` и опечатка в таблице режимов `audit-self-2026-11-27.md`
Вердикт: NIT
Серьёзность: informational
Где: `CHANGELOG.md:54`; `audit-self-2026-11-27.md:60`
Воспроизведение:
- В `CHANGELOG.md:54` (запись о раунде 8 / MWG) указано «Покрытие — `tests/test_round8_audit.py` (всего 146 тестов)», тогда как в хронологически более поздней записи раунда 9 (`CHANGELOG.md:133`) остаётся «(всего 128 тестов)», а в записи раунда 10 (`CHANGELOG.md:115`) число тестов не указано.
- В историческом `audit-self-2026-11-27.md:60` указано `merge-json (trae/claude/gemini/generic), merge-toml (codex), write-file/none (opencode/pi)`, хотя фактически `opencode` использует `merge-json`, а `generic` — `none`.
Рекомендация: В `CHANGELOG.md:54` убрать сквозную сумму тестов (или вернуть `116`, перенеся «всего 146 тестов» в запись раунда 10). Исторический `audit-self-2026-11-27.md` можно не трогать.

## 4. Универсальность для разных агентов разработки

После `4e84c6d` и `6d6f8fe` универсальный слой хостов вышел на высокий уровень: все 7 адаптеров (`trae`, `codex`, `opencode`, `pi`, `claude`, `gemini`, `generic`) динамически покрыты тестами раскладок, `merge-toml` безопасно валидирует и экранирует TOML, `claude` генерирует чистый frontmatter без пустого `paths:`, `pi`/`generic` работают без `archcore` в `PATH`, а `gemini + --profile algoinsight` стал идемпотентным с реальным `graphify 0.9.121`.

| Хост | Статус | Что работает | Что мешает / что улучшить |
|---|---|---|---|
| **TRAE** (`trae`) | `reference` | Полный эталон; `.trae/specs` снова в `HOST_DOC_ROOT_CANDIDATES`; `graphify` идемпотентен | `C03` — ложный пропуск `graphify`, если в пути репо есть `graphify`. |
| **Codex** (`codex`) | `verify` | `merge-toml` закрыт (`tomllib`, экранирование, конфликт с `archcore init --agent codex-cli`, top-level keys, маркеры) | `C03` — guard не видит `.codex/skills/graphify`; на Python < 3.11 без `tomllib`/`tomli` `TOML_TABLE_RE` не ловит `[mcp_servers."archcore"]` и inline-таблицу; требуется `[V]` на живом Codex. |
| **Claude Code** (`claude`) | `verify` | `.mcp.json` совместим с `archcore init --agent claude-code`; `.claude/rules/*.md` без пустого `paths:`; `CLAUDE.md` с нейтральной иерархией; `graphify` идемпотентен | `C03` (путь с `graphify`); требуется `[V]` на живом Claude Code. |
| **opencode** (`opencode`) | `verify` | `opencode.json` совместим с `archcore init --agent opencode`, `instructions` защищён, `graphify` идемпотентен | `C03` (путь с `graphify`); JSONC требует ручной очистки (задокументировано); требуется `[V]` на живом opencode. |
| **Gemini CLI** (`gemini`) | `verify` | `.gemini/settings.json` совместим с `archcore init --agent gemini-cli` (сохраняет `hooks`); повторный `--profile algoinsight` с `graphify 0.9.121` теперь идемпотентен (`dirty=[]`) | `C03` (путь с `graphify`); требуется `[V]` на живом Gemini CLI. |
| **pi agent** (`pi`) | `verify` | `HOST_MCP_MODE=none` работает без `archcore`; `graphify` идемпотентен | Формат MCP не подтверждён (честно помечено `verify`). |
| **generic** (`generic`) | `verify` | `HOST_MCP_MODE=none` без `archcore`; чистый fail-first при `--profile algoinsight` | `C01` — тест `NoMcpHostTests` падает, если `python3` и `archcore` лежат в одном каталоге `PATH`. |

## 5. Проверки

Среда: изолированный Docker-контейнер `ai-sdlc-audit:local` (`--network none`, read-only клон `/src` с `core.autocrlf=false` → одноразовый `/tmp/kit`): `Python 3.14.7`, `GNU bash 5.2.37(1)-release`, `GNU Make 4.4.1`, `ShellCheck 0.10.0`, `archcore v0.15.9`, `graphify 0.9.121`, плюс нативные проверки `web-legacy-scan.py` на Windows. Сеть, ключи и секреты не использовались.

| Команда | Код | Результат (дословно) |
|---|---|---|
| `git rev-parse HEAD` | `0` | `6d6f8fe867d65a4e2847d992a6668586c3a3f5e4` |
| `make test` (штатный `PATH`, `python3` и `archcore` в `/usr/local/bin`) | `2` | `Ran 146 tests in 14.907s — FAILED (failures=3)` (все 3 — `NoMcpHostTests`, см. `C01`) |
| `PATH="/tmp/only-py:/usr/bin:/bin" make test` (`python3` в отдельном каталоге) | `0` | `Ran 146 tests in 15.673s — OK` (`skipped=0`, включая все 3 `tomllib`-теста!) |
| `make verify` | `0` | `OK: dry-run чист`; `OK: идемпотентно`; итоговое дерево — 34 пути |
| `make lint` | `0` | `OK: shellcheck` (реальный `ShellCheck 0.10.0`) |
| `make audit REPO=/tmp/kit` | `0` | `документов: 26; требований: 0; связей: 4; связи по типам: {'implements': 2, 'verifies': 1, 'refines': 1}; trace completeness: <нет требований>; по статусу: {'accepted': 1, '<none>': 25}; по lifecycle: {'approved': 1, '<none>': 25}; коммитов, затрагивающих документацию: 12` |
| `bash -n bootstrap.sh` | `0` | пустой вывод |
| `git diff --check` | `0` | пустой вывод |
| `python3 -m py_compile template/tools/*.py` | `0` | пустой вывод |
| `./bootstrap.sh --repo /tmp/dryrun-full --dry-run` | `0` | 31 строка `[dry-run] created ...`, `Dry-run завершён. Изменения не применялись.`, `LEFTOVER=` |
| Повторный apply по всем 7 хостам (`trae`..`generic`) | `0` | Для всех 7 хостов: `rc1=0`, `rc2=0`, `git status --porcelain` пуст |
| Повторный apply `--profile algoinsight` с реальным `graphify 0.9.121` | `0` / `1` | `trae`/`codex`/`opencode`/`pi`/`claude`/`gemini`: `rc1=0 rc2=0 dirty=[]`; `generic`: `rc=1` (fail-first) |
| `archcore check` на `/tmp/kit` | `0` | `{"documents":1,"totals":{"dangling_code_citation":1},"findings":[{"kind":"dangling_code_citation","subject":"spec-1.spec","evidence":"audit-external-gemini-2026-11-27.md","count":3}]}` (`draft_cited_by_code` устранён) |
| `archcore doctor` на `/tmp/kit` | `0` | `All checks passed!` |
| Статическая проверка ссылок, токенов и утечек | `0` | `BROKEN_REL_LINKS=0`, `UNKNOWN_TOKENS={}`, `personal_path=0`, `evidence_as_research=0` |
| Нативно Windows: `web-legacy-scan.py` (HTML проза + `<script>`) | `0` | `scanned.files=1`, `by_category={"js":0,"html":1,"css":0}`, 1 находка `src/page.html:3 legacy-var` (проза на строке 1 проигнорирована) |

<details>
<summary>План `./bootstrap.sh --repo /tmp/dryrun-full --dry-run` (дословно)</summary>

```text
Репозиторий:  /tmp/dryrun-full
Хост:         trae
Проект:       dryrun-full
DOC_ROOT:     <не найден — нейтральная формулировка>
Baseline:     <по умолчанию MWG>
Профиль:      <нет>
archcore:     /usr/local/bin/archcore
Режим:        dry-run
with-ci:      0

[dry-run] Бэкап состояния A: /tmp/dryrun-full/.sdlc-backup-A
[dry-run] created   /tmp/dryrun-full/.trae/rules/sdlc-core.md
[dry-run] created   /tmp/dryrun-full/.trae/rules/sdlc-gates.md
[dry-run] created   /tmp/dryrun-full/.trae/mcp.json
[dry-run] created   /tmp/dryrun-full/.trae/ai-sdlc/playbooks/README.md
[dry-run] created   /tmp/dryrun-full/.trae/ai-sdlc/playbooks/android.md
[dry-run] created   /tmp/dryrun-full/.trae/ai-sdlc/playbooks/ios.md
[dry-run] created   /tmp/dryrun-full/.trae/ai-sdlc/playbooks/kotlin-jvm.md
[dry-run] created   /tmp/dryrun-full/.trae/ai-sdlc/playbooks/node.md
[dry-run] created   /tmp/dryrun-full/.trae/ai-sdlc/playbooks/python.md
[dry-run] created   /tmp/dryrun-full/.trae/ai-sdlc/playbooks/web.md
[dry-run] created   /tmp/dryrun-full/.trae/ai-sdlc/agents/egm-comprehension.md
[dry-run] created   /tmp/dryrun-full/.trae/ai-sdlc/agents/egm-critic.md
[dry-run] created   /tmp/dryrun-full/.trae/ai-sdlc/agents/egm-readiness.md
[dry-run] created   /tmp/dryrun-full/.trae/ai-sdlc/agents/egm-zoom-out.md
[dry-run] created   /tmp/dryrun-full/.trae/ai-sdlc/spec-package/README.md
[dry-run] created   /tmp/dryrun-full/.trae/ai-sdlc/spec-package/SPEC.tmpl.md
[dry-run] created   /tmp/dryrun-full/.trae/ai-sdlc/spec-package/evidence-bundle.md
[dry-run] created   /tmp/dryrun-full/.trae/ai-sdlc/spec-package/observation-loop.md
[dry-run] created   /tmp/dryrun-full/.trae/ai-sdlc/spec-package/security-checklist.md
[dry-run] created   /tmp/dryrun-full/.trae/ai-sdlc/spec-package/traceability.md
[dry-run] created   /tmp/dryrun-full/.trae/ai-sdlc/contracts/README.md
[dry-run] created   /tmp/dryrun-full/.trae/ai-sdlc/context/compilation.md
[dry-run] created   /tmp/dryrun-full/.trae/ai-sdlc/metrics/sdd-metrics.md
[dry-run] created   /tmp/dryrun-full/.trae/ai-sdlc/hosts/README.md
[dry-run] created   /tmp/dryrun-full/.trae/ai-sdlc/hosts/hosts.conf
[dry-run] created   /tmp/dryrun-full/.trae/ai-sdlc/tools/sdd_audit.py
[dry-run] created   /tmp/dryrun-full/.trae/ai-sdlc/tools/web-legacy-scan.py
[dry-run] created   /tmp/dryrun-full/.trae/ai-sdlc/tools/README.md
[dry-run] created   /tmp/dryrun-full/.trae/skills/egm-review/SKILL.md
[dry-run] created   /tmp/dryrun-full/AGENTS.md
[dry-run] created   /tmp/dryrun-full/.gitignore

Dry-run завершён. Изменения не применялись.
```

</details>

## 6. Ограничения

- **Живые клиенты хост-агентов (`[V]`):** не проверялись реальные сессии TRAE, Codex, Claude Code, opencode, Gemini CLI и pi agent (фактическое подхватывание `.claude/rules/*.md`, `.ai-sdlc/rules/*.md`, субагентов `egm-review` и MCP-вызовов из UI/CLI агента).
- **Деградация `merge-toml` на Python < 3.11 без `tomli`:** на Python 3.14.7 `tomllib` присутствует, поэтому валидация `[mcp_servers."archcore"]` и inline-таблиц `[mcp_servers]\narchcore = {...}` срабатывает. На Python 3.9/3.10 без `tomli` `validate_toml()` пропускается, и `TOML_TABLE_RE` ловит только стандартный `[mcp_servers.archcore]` (стоит учитывать как ограничение старого интерпретатора).
- **Нативный Windows `bootstrap.sh` (Git Bash / MSYS2):** полный прогон `bootstrap.sh` под Windows Git Bash не выполнялся; на Windows проверены Python-инструменты, а экранирование путей `C:\Users\...` в TOML проверено через `tomllib` в Linux-песочнице.
- **`dangling_code_citation` в `archcore check`:** единственная оставшаяся запись (`spec-1.spec` в `audit-external-gemini-2026-11-27.md`) вызвана текстом примера из отчёта раунда 1, не дефектом kit (корень причины — парсинг цитат `archcore` по markdown-отчёту).
