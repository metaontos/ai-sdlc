# Внешний аудит kit ai-sdlc

Дата: 2026-11-27. Объект: ai-sdlc @ `3efb946947c0e1836b72446e8aa3e686cc4629bc` (`3efb946`).

## 1. Резюме

Вердикт: **требуются исправления (1 BLOCK, 11 FIX, 1 NIT)**. В полноценном POSIX-окружении с реальными `make`, `shellcheck`, `archcore v0.15.9` и `graphify 0.9.121` все штатные проверки зелёные (`make test` — **116/116 PASS**, `make verify` — **PASS**, `make lint` — **PASS**, `make audit` — **PASS**), 183 относительные ссылки валидны и все 4 хоста идемпотентны на штатном входе. Однако аудит выявил блокирующий обход валидации токенов через HTML-маркеры `AGENTS.md`, ломающий идемпотентность (A01), критические расхождения модели спецификаций/TRACE/Goldfish с реальным `archcore v0.15.9` (A04: отбрасывание `id:`/`lifecycle:` при `create_document`/`update_document`, пропуск обязательного `filename` в `egm-review`, конфликт типов связей `add_relation`), инъекцию frontmatter через `\u2028` (A02), невыполнение MUST-валидации `{{BASELINE_TARGET}}` (A03) и утечку TRAE/Praxis/расхождение путей скиллов с реальными хостами (`graphify` + `archcore`) (A08, раздел 4).

## 2. Повторная проверка заявленных инвариантов

- **Ядро host-agnostic и zero-dependency (только `python3` stdlib, без внешних пакетов, ключей и сетевых вызовов в рабочем пути):** **частично нарушен**. Часть *zero-dependency / без ключей / без сети* **подтверждена** (`bootstrap.sh`, `sdd_audit.py`, `web-legacy-scan.py` и `tests/*.py` используют только stdlib и POSIX-утилиты; весь пакет `make test` и интеграции `archcore`/`graphify` прошли при `--network none`). Часть *host-agnostic* **нарушена** — см. **A08** и раздел 4.
- **Инструменты read-only (ничего не пишут и не меняют в целевом репозитории):** **подтверждён**. `template/tools/sdd_audit.py` и `template/tools/web-legacy-scan.py` только читают файлы, каталоги и `git log --oneline`. (Замечания по точности и совместимости с Archcore/Windows — **A02**, **A04**, **A09**, **A12**.)
- **Контракт токенов (`template/` использует только объявленные в `test_round6_audit.py` токены; целостность цепочки в `bootstrap.sh`):** **подтверждён** в исполняемом коде (`test_templates_use_only_declared_tokens` проходит: 8 использованных токенов из 10 объявленных, 0 необъявленных, цепочка `bootstrap.sh` цельна; расхождения валидации и документации — **A01**, **A02**, **A03**, **A11**).
- **Идемпотентность (повторный apply не меняет файлы):** **нарушен на граничном входе (см. A01)** и **на уровне плана/dry-run с `--profile algoinsight` (см. A05)**; на штатном входе для всех 4 хостов (`trae`, `codex`, `opencode`, `pi`), а также после `archcore init` и реального `graphify install --profile algoinsight` повторный apply оставляет `git status --porcelain` пустым (`make verify` — **PASS**).
- **Границы обязательных ресурсов (`required_groups` в `bootstrap.sh`; отсутствие ресурса → fail-first без traceback):** **подтверждён** в POSIX-прогоне (`RequiredTemplateTests` и `MissingCiTemplateTests` в `make test` 116/116 **PASS**, плюс `bootstrap.sh:83-86,95,102,224-228,230-251`).

## 3. Новые находки

### A01. Инъекция managed-маркера через `--baseline-target` / `--doc-root` ломает идемпотентность
Вердикт: BLOCK
Серьёзность: major
Где: `bootstrap.sh:254-261`, `bootstrap.sh:273-278`, `template/agents-sdlc-block.md:22,85,101`
Воспроизведение: `validate_token_value()` отклоняет C0 (`< 0x20`), `0x7F`, backtick и `{{`/`}}`, но пропускает HTML-комментарии, включая managed-маркеры `AGENTS.md`. В песочницах Windows и Linux (`ai-sdlc-audit:local` с реальным `archcore`):
```bash
./bootstrap.sh --repo "$R" --baseline-target '<!-- ai-sdlc-toolkit:end -->'   # exit=0
./bootstrap.sh --repo "$R" --baseline-target '<!-- ai-sdlc-toolkit:end -->'   # exit=1
```
Наблюдаемый результат: первый apply завершается с `exit=0` и записывает второй маркер `<!-- ai-sdlc-toolkit:end -->` в `AGENTS.md:85`; повторный apply падает с `exit=1` и сообщением `Ошибка: неверное число или порядок managed-маркеров в .../AGENTS.md`. То же воспроизводится с `--doc-root '<!-- ai-sdlc-toolkit:end -->'` (`apply1 exit=0`, `apply2 exit=1`). Должно быть: отказ fail-first на первом запуске без записи файлов.
Рекомендация: в `bootstrap.sh:validate_token_value()` отклонять подстроки `<!--` и `-->` (либо `START`/`END`); добавить регрессии в `tests/test_round5_audit.py` для чистого маркера без `\n`/backtick в `--baseline-target`, `--doc-root` и `--project-name`.

### A02. Несогласованное разбиение строк в `sdd_audit.py` (`splitlines()` в frontmatter vs `re.split`) и инъекция YAML-полей через `\u2028`
Вердикт: FIX
Серьёзность: major
Где: `template/tools/sdd_audit.py:76-82,128`, `bootstrap.sh:256`
Воспроизведение: `content_lines()` использует `re.split(r"\r\n?|\n", text)`, но `parse_frontmatter()` на строке 77 осталась на `text.splitlines()` (режет по `\x0b`, `\x0c`, `\x85`, `\u2028`, `\u2029`), а `validate_token_value()` в `bootstrap.sh:256` не блокирует `\x85`, `\u2028`, `\u2029`:
1. Документ `docs/SPEC.md` с текстом `"---\nid: SPEC-1\ntitle: ok\u2028---\n## R-001\nMUST work.\n---\n# Trace links\nmod implements R-001\ntest verifies R-001\n"` при прогоне `sdd_audit.py --trace --json` даёт `exit=0`, `requirements: 0`, `edges: 2`, `trace_completeness: null` (`R-001` проглочено шапкой).
2. `./bootstrap.sh --repo "$R" --doc-root $'docs\u2028status: accepted\u2028lifecycle: verified'` даёт `exit=0`; после копирования `SPEC.tmpl.md` в `docs/SPEC.md` аудит показывает `"by_status": {"accepted": 1}, "by_lifecycle": {"verified": 1}` вместо `draft`.
Рекомендация: заменить `text.splitlines()` в `sdd_audit.py:77` на `re.split(r"\r\n?|\n", text)`; в `bootstrap.sh:256` отклонять C1 и Unicode-разделители (`0x7F <= ord(ch) <= 0x9F or ch in "\u2028\u2029"`).

### A03. `--baseline-target` принимает произвольные значения вопреки собственной спецификации MWG, а спека MWG остаётся `draft`
Вердикт: FIX
Серьёзность: major
Где: `bootstrap.sh:277-278,288`, `.archcore/web/web-modern-web-guidance-integration.spec.md:50,55`
Воспроизведение:
1. Спека `.archcore/web/web-modern-web-guidance-integration.spec.md:50` требует: `2. IF {{BASELINE_TARGET}} содержит неизвестное значение, THEN kit MUST отклонить подстановку и перечислить допустимые значения.` На входе `./bootstrap.sh --repo "$R" --baseline-target "banana-unknown"` установщик вернул `exit=0` и записал `` `banana-unknown` `` в `AGENTS.md:85`, `sdlc-core.md:100` и `playbooks/web.md:9`.
2. Реальный `archcore check --project /tmp/kit` вернул `finding`: `{"kind":"draft_cited_by_code","doc":".archcore/web/web-modern-web-guidance-integration.spec.md","evidence":"DECISIONS.md","count":1,"status":"draft"}`, а `archcore status` выдал 5 предупреждений по одиночным тегам.
Рекомендация: добавить в `bootstrap.sh` валидацию `--baseline-target` по допустимому набору Baseline (с выводом допустимых значений при отказе) либо явно актуализировать спеку MWG и её статус через Archcore MCP.

### A04. Контракты `ai-sdlc` (frontmatter `lifecycle:`/`id:`, `egm-review`, типы TRACE, `evidence`, список MCP tools) расходятся с реальным `archcore v0.15.9`
Вердикт: FIX
Серьёзность: major
Где: `template/spec-package/SPEC.tmpl.md:2-8`, `template/spec-package/README.md:17,43-47`, `template/spec-package/traceability.md:9-26`, `template/spec-package/evidence-bundle.md:6`, `template/skill/egm-review/SKILL.md:54-58`, `template/tools/sdd_audit.py:31-40,249`, `template/rules/sdlc-core.md:12-14`, `CHECKLIST.md:10-11`
Воспроизведение: Проверено на живом stdio MCP-сервере `archcore mcp --project` (`v0.15.9`) в одноразовом git-репозитории:
1. **`create_document` и `update_document` отбрасывают произвольные YAML-поля:** при передаче в `create_document` / `update_document` тела из `SPEC.tmpl.md` с `---\nid: SPEC-1\nstatus: draft\nlifecycle: review\n---` сервер записывает на диск `.archcore/spec-1.spec.md` только с `title` и `status`: `id:` и `lifecycle:` удаляются. В результате `sdd_audit.py` на документах, созданных через Archcore MCP, возвращает `"by_lifecycle": {"<none>": 2}` и пропускает их в `orphan_documents` (`sdd_audit.py:249` требует `if doc["id"]`). Это подтверждается и собственной спекой kit `.archcore/web/web-modern-web-guidance-integration.spec.md`, в которой нет `id:` и `lifecycle:`.
2. **`egm-review/SKILL.md:55-58` вызывает ошибку `create_document`:** скилл перечисляет `type`, `directory`, `status`, `title`, но не требует `filename`. Реальный MCP-вызов `create_document` без `filename` возвращает `isError: true`: `required argument "filename" not found`; имя `SPEC-1` также отклоняется (`invalid filename "SPEC-1": must be lowercase alphanumeric with hyphens`).
3. **Расхождение типов связей `add_relation` и `sdd_audit.py`:** `archcore v0.15.9` `add_relation` допускает только `['related', 'implements', 'extends', 'depends_on', 'supports', 'contradicts', 'supersedes']`; передача `derives-from`, `satisfies`, `verifies` из `traceability.md` даёт `isError: true` (`invalid relation type`). При этом рекомендованный в `traceability.md:26` fallback `rel:derives-from` и архкоровский `depends_on` (с подчёркиванием) не распознаются `sdd_audit.py` (`RELATIONS` содержит только `depends-on` с дефисом и не поддерживает `rel:*` — оба ребра в `.archcore/spec-1.spec.md` дали `0` связей).
4. **Имена типов/инструментов:** в `archcore v0.15.9` есть нативный тип `evidence` (сохраняется в `.archcore/process/evidence/*.evidence.md`), тогда как `spec-package/README.md:17` и `evidence-bundle.md:6` предписывают `type: research`; `CHECKLIST.md:10-11` указывает `list_relation` вместо фактического `list_relations`, а `sdlc-core.md:12-14` не перечисляет `init_project`, `list_relations`, `install_host_config` (всего 11 инструментов).
Рекомендация: хранить `id:`/`lifecycle:` в мета-заголовке или секции тела (вне YAML-шапки, если запись идёт через `archcore` MCP) и обучить `sdd_audit.py` читать эти поля, `depends_on` и префикс `rel:*`; добавить требование lowercase-kebab `filename` в `egm-review/SKILL.md` и `spec-package/README.md`; привести `evidence` (`type: evidence`) и список 11 MCP-инструментов в соответствие с `archcore v0.15.9`.

### A05. `--profile algoinsight` дважды логирует `updated` для `sdlc-core.md` на неизменённом репо и создаёт ложный бэкап
Вердикт: FIX
Серьёзность: minor
Где: `bootstrap.sh:396-411`, `bootstrap.sh:524-545`, `ONBOARDING.md:110`, `template/agents-sdlc-block.md:106`
Воспроизведение: При повторном запуске `./bootstrap.sh --repo "$R" --host <host> --profile algoinsight --doc-root docs` (проверено с реальным `graphify` для всех 4 хостов `trae`, `codex`, `opencode`, `pi`) в stdout выводятся две строки `updated .../.ai-sdlc/rules/sdlc-core.md` (или `.trae/rules/sdlc-core.md`), хотя `git status --porcelain` после него пуст. На `--dry-run` также выводятся два ложных `[dry-run] updated`. Если первый apply был с `--no-backup`, повторный без `--no-backup` сохраняет неизменённый `sdlc-core.md` в `.sdlc-backup-A` (`файлов: 1`).
Рекомендация: вычислять итоговый контент файла правила (база + дополнение профиля) в памяти до единственного вызова `write_text(dst, content)` и `report(...)`.

### A06. Отсутствующее значение CLI-флага падает молча (`shift 2`), а валидация `--host` через `grep -qw` интерпретирует regex и опции
Вердикт: FIX
Серьёзность: minor
Где: `bootstrap.sh:65-79`, `bootstrap.sh:96-101`
Воспроизведение:
- `./bootstrap.sh --repo "$R" --host` → `exit=1`, stderr/stdout пусты (`shift 2` под `set -e`).
- `./bootstrap.sh --repo "$R" --host ".." --dry-run` → `exit=1`, `Ошибка: нет .../template/hosts/../host.conf` (regex `..` совпадает со словом `pi` в `KNOWN_HOSTS`).
- `./bootstrap.sh --repo "$R" --host "-v" --dry-run` → в stderr утекает `Usage: grep [OPTION]...` до сообщения об ошибке.
Рекомендация: проверять `[[ $# -ge 2 ]]` в `case`; для `--host` запрещать `*/*`, `.`, `..` и проверять точное равенство слову из `KNOWN_HOSTS` в цикле (без `grep -qw`).

### A07. `merge-json` для `HOST_MCP_JSON_UNION` молча перезаписывает не-списочный ключ `instructions` и не поддерживает JSONC в `opencode.json`
Вердикт: FIX
Серьёзность: minor
Где: `bootstrap.sh:439-457`
Воспроизведение:
1. Существующий `opencode.json` вида `{"instructions": "custom-rules.md", "mcp": {}}` после `./bootstrap.sh --repo "$R" --host opencode` (`exit=0`) молча заменяет `"custom-rules.md"` на `[".ai-sdlc/rules/sdlc-core.md", ".ai-sdlc/rules/sdlc-gates.md"]`.
2. Существующий `opencode.json` с комментарием `// user comment` (допустимый JSONC OpenCode) вызывает отказ `exit=1` (`невалидный JSON`).
Рекомендация: при не-списочном значении `union_key` завершаться fail-first (`raise SystemExit(...)`); документировать требование строгого JSON для `opencode.json` либо поддержать разбор JSONC.

### A08. Утечка хост-специфики TRAE/Praxis в ядро и расхождение путей скиллов/MCP адаптеров с реальными `archcore` и `graphify`
Вердикт: FIX
Серьёзность: major
Где: `template/rules/sdlc-core.md:2-4,62-63`, `template/rules/sdlc-gates.md:2-4,29,37,54`, `template/agents-sdlc-block.md:49-50,73,102-103`, `template/skill/egm-review/SKILL.md:13,18`, `template/spec-package/evidence-bundle.md:53`, `bootstrap.sh:144,481`, `template/tools/sdd_audit.py:54`, `template/hosts/{codex,opencode,pi}/host.conf`, `template/hosts/opencode/opencode.json.tmpl:4-5`
Воспроизведение: Подтверждено прямым чтением и совместными прогонами с `archcore v0.15.9` и `graphify 0.9.121`:
1. При запуске `./bootstrap.sh --host <host> --profile algoinsight` с реальным `graphify 0.9.121`:
   - для `codex`: `ai-sdlc` кладёт скилл `egm-review` в `.ai-sdlc/skills/egm-review/SKILL.md` и MCP-фрагмент в `.ai-sdlc/hosts/codex/mcp.config.toml`, тогда как `graphify install --platform codex --project` и `archcore init --agent codex-cli` кладут скиллы/хуки/MCP в `.codex/skills/graphify/`, `.codex/hooks.json`, `.codex/config.toml`;
   - для `opencode`: `ai-sdlc` кладёт скилл в `.ai-sdlc/skills/`, а `graphify` — в `.opencode/skills/graphify/` (и `.opencode/plugins/graphify.js`); вдобавок `opencode.json.tmpl:4-5` ссылается на `{{NEUTRAL_ROOT}}/rules/` вместо `{{RULES_DIR}}/` и грузит conditional `sdlc-gates.md` постоянно;
   - для `pi`: `ai-sdlc` кладёт скилл в `.ai-sdlc/skills/`, а `graphify` — в `.pi/skills/graphify/` (причём для `pi` `graphify` не добавляет секцию в `AGENTS.md`).
2. `sdlc-core.md` и `sdlc-gates.md` несут TRAE/Cursor frontmatter (`alwaysApply`, `globs`) и предписывают TRAE-плагин Praxis (`using-praxis`, `praxis-review`/`praxis:review`), который отсутствует на не-TRAE хостах.
3. `.trae/specs` зашито в `bootstrap.sh:144`, `sdd_audit.py:54` и `agents-sdlc-block.md:102-103`; целевой `AGENTS.md` захардкожен в `bootstrap.sh:481` (тогда как `archcore init` и `graphify` для `claude` пишут в `CLAUDE.md`, для `gemini` — в `GEMINI.md`); `archcore init --agent trae` не поддерживается (`unknown agent "trae"`).
Рекомендация: см. конкретные правки в разделе 4 (параметризовать `HOST_AGENTS_FILE`, `HOST_RULE_FRONTMATTER`, добавить `merge-toml`, синхронизировать `HOST_SKILLS_DIR` с реальными каталогами хостов / `.agents/skills`, отделить абстрактный workflow от плагина Praxis).

### A09. Непереносимость `sdd_audit.py` на Windows (`\` в области документа) и неработоспособность `Makefile` под нативным Windows `make`
Вердикт: FIX
Серьёзность: minor
Где: `template/tools/sdd_audit.py:46,165`, `template/tools/web-legacy-scan.py:163`, `Makefile:4,20-50`
Воспроизведение:
1. В песочнице Windows при `docs/a.md`, `docs/b.md` и `docs/TRACE.md` с `mod implements docs/a.md/R-001` `sdd_audit.py:165` формирует область `docs\a.md` (`str(relative)`), которая не матчится с `docs/a.md/R-001` (и `\` не разрешён в `ID_PATTERN`), возвращая `orphan_requirements: ["docs\\a.md/R-001", "docs\\b.md/R-001"]` и `trace_completeness: 0.0` вместо `0.5`.
2. При установке нативного GNU Make 4.4.1 (`ezwinports.make`) на Windows `make test`, `make verify`, `make lint` и `make audit` падают (`exit=2`), потому что `Makefile:4` задаёт `SHELL := /bin/bash`, а цели используют inline env `PYTHONDONTWRITEBYTECODE=1 python3 ...` и POSIX `test`/`{` (`make lint` и `make audit` проходят на Windows только с явным `SHELL=C:/PROGRA~1/Git/bin/bash.exe`).
Рекомендация: использовать `.as_posix()` в `sdd_audit.py:165` и `web-legacy-scan.py:163`; в `README.md` явно указать требование POSIX-окружения (Linux/macOS/WSL/Git Bash с `SHELL=...`) для `Makefile`, либо вынести `make test` в cross-platform форму без POSIX inline-env.

### A10. Противоречия в процессных документах: порядок Verification/Convergence, словарь TRACE, число гейтов и пустой `--doc-root`
Вердикт: FIX
Серьёзность: minor
Где: `template/spec-package/README.md:39-40,56-65,75`, `docs/methodology/sdd-methodology.md:291-302,410-416,685-686,750-756,812-820`, `template/spec-package/SPEC.tmpl.md:5`, `template/spec-package/evidence-bundle.md:18`, `template/agents-sdlc-block.md:101`, `docs/course/06-capstone/README.md:106`
Воспроизведение:
1. `template/spec-package/README.md:57-58` (и модули 00, 03 курса) ставят стадию **7. Verification** (`implemented → verified`) раньше **8. Convergence**, хотя в том же файле (строки 39-40, 64, 75), `sdlc-core.md:68` и `sdlc-gates.md:26-29` Convergence идёт *до* review/verification и поднимает статус до `implemented`.
2. `docs/methodology/sdd-methodology.md:291-302` и пример §15:750-756 используют 10 типов связей с подчёркиваниями (`depends_on`, `observed_by`, `decides`, `constrains`, `violates`), тогда как `traceability.md` и `sdd_audit.py` используют 8 дефисных типов; §8.1:410-416 описывает 5 гейтов вместо 9; §14.4:685-686 называет профили «переопределением» (заменено на дополнение в D-k25); Приложение A:812-820 не содержит `lifecycle:` и `locus:`.
3. На репозитории без `DOC_ROOT` строка `AGENTS.md:101` рендерится в невалидную CLI-команду `--doc-root Документация проекта`. В `SPEC.tmpl.md:5` в комментарии `lifecycle:` пропущен `rejected`; в `evidence-bundle.md:18` и `06-capstone/README.md:106` указано `sdd_audit` вместо `sdd_audit.py`.
Рекомендация: синхронизировать порядок стадий (Convergence перед Verification/Review), словарь связей, таблицу 9 гейтов и формулировку `--doc-root` в `agents-sdlc-block.md:101`.

### A11. Устаревшие утверждения в `DECISIONS.md` и неполная синхронизация документации после раунда 8 (MWG)
Вердикт: FIX
Серьёзность: minor
Где: `DECISIONS.md:25,75,344`, `README.md:94,124`, `ONBOARDING.md:127`, `CHECKLIST.md:25`, `docs/methodology/sdd-methodology.md:626,657,689`, `docs/course/cheat-sheet.md:33-34,84-87,192`, `docs/course/01-install/README.md:29-38,105-107`, `docs/course/02-workflow/README.md:39`, `docs/course/05-contribute/README.md:119,129-131`
Воспроизведение:
1. `DECISIONS.md:344` (D-k29) утверждает, что `RULES_DIR` не используется ни в одном шаблоне, хотя `template/agents-sdlc-block.md:103` использует `{{RULES_DIR}}`.
2. `DECISIONS.md:25` (D-k2) заявляет fallback `PROJECT_NAME` на имя `git-remote`, которого нет в `bootstrap.sh:142` (только `basename "$REPO"`).
3. Флаг `--baseline-target`, токен `{{BASELINE_TARGET}}`, `playbooks/web.md` и `web-legacy-scan.py` (D-k31) не отражены в таблицах состава/флагов/токенов в `README.md`, `ONBOARDING.md`, `CHECKLIST.md`, `sdd-methodology.md`, `cheat-sheet.md`, модулях `01` и `05`.
4. `docs/course/02-workflow/README.md:39` содержит битую текстовую ссылку ``file `../../template/rules/sdlc-core.md` `` (неверная глубина и таблица triage находится в `METHODOLOGY.md`).
Рекомендация: обновить D-k29, D-k2, справочные списки MWG и ссылку в модуле 02.

### A12. Неточности учёта и покрытия в `web-legacy-scan.py` (`scanned` vs `inconclusive`, симлинк `--path`, inline JS/CSS в `.html`)
Вердикт: FIX
Серьёзность: minor
Где: `template/tools/web-legacy-scan.py:62-64,105-120,166-183`, `template/tools/README.md:69`
Воспроизведение:
1. Нечитаемый `src/bad.js` (`b"\xff\xfe\n"`) учитывается одновременно в `"scanned": {"files": 1, "by_category": {"js": 1}}` и в `"inconclusive"` (счётчик увеличивается до `read_text()`).
2. `template/tools/README.md:69` утверждает «симлинки не разворачиваются», но `--path link.js` (через `resolve_paths()` на строке 111) разворачивает симлинк на `src/real.js` и возвращает `findings: 1`. При `PermissionError` на `os.scandir` (`chmod 000` в POSIX-песочнице под `nobody`) в `inconclusive` пишется только путь без причины ошибки (`exc`).
3. `EXT_CATEGORIES` задаёт для `.html`/`.htm` только `("html",)` — встроенные `<script>var x=1; document.write(1);</script>` и `<style>-webkit-...</style>` внутри HTML не сканируются (`findings: 0`).
Рекомендация: инкрементировать `scanned`/`by_category` после успешного `read_text()`, унифицировать формат `inconclusive` и политику `--path` симлинков с `tools/README.md`, добавить опциональный/базовый скан JS/CSS-блоков в `.html`/`.htm`.

### A13. Персональный путь автора `/Users/aleksandrelizarov/Documents/ai-sdlc` в 16 файлах kit и пропуск `__pycache__/` в `.gitignore`
Вердикт: NIT
Серьёзность: informational
Где: `template/skill/ai-sdlc-bootstrap/SKILL.md:13`, `ONBOARDING.md:6`, `PROMPT.md:12,17,19`, `DECISIONS.md:4`, `docs/course/` (12 файлов), `audit-*.md` (41 `file://` ссылка), `.gitignore`
Воспроизведение: Поиск `/Users/[A-Za-z0-9_.-]+` находит 63 вхождения (включая устанавливаемый skill `template/skill/ai-sdlc-bootstrap/SKILL.md:13`), а `python3 -m py_compile template/tools/*.py` оставляет неотслеживаемый `template/tools/__pycache__/`, т.к. `.gitignore` не игнорирует `__pycache__/`.
Рекомендация: заменить персональный путь на `<PATH_TO_AI_SDLC>` / `${AI_SDLC_KIT}` в шаблонах и операционных документах; добавить `__pycache__/` в `.gitignore`.

## 4. Универсальность для разных агентов разработки

**Общая оценка:** слой адаптеров `template/hosts/` (`host.conf`, `hosts.conf`, нейтральный корень `HOST_NEUTRAL_ROOT`) задаёт правильную архитектуру, но в текущем виде (`3efb946`) реальную живую модель поддерживает только `trae`. Протокольные прогоны с `archcore v0.15.9` и `graphify 0.9.121` подтвердили, что раскладки не-TRAE адаптеров (`codex`, `opencode`, `pi`) расходятся с фактическими путями этих инструментов, а `claude`, `gemini` и `generic` в `hosts.conf` отсутствуют.

### Что «протекает» из конкретного хоста в общее ядро

1. **TRAE/Cursor YAML-шапка правил (`alwaysApply`/`globs`):** зашита в `template/rules/sdlc-core.md:1-5` и `sdlc-gates.md:1-5`. Другие хосты либо игнорируют эти поля, либо (как `opencode.json`) подгружают `sdlc-gates.md` постоянно как `always-on`.
2. **TRAE-плагин Praxis:** `METHODOLOGY.md:22` определяет Praxis как `плагин TRAE`, но `sdlc-core.md`, `sdlc-gates.md`, `agents-sdlc-block.md`, `evidence-bundle.md` и `egm-review/SKILL.md` жёстко требуют вызова скиллов `using-praxis` и `praxis-review`/`praxis:review`.
3. **Хардкод `.trae/specs` и `AGENTS.md`:** `.trae/specs` зашит в `bootstrap.sh:144`, `sdd_audit.py:54` и `agents-sdlc-block.md:102-103`. `bootstrap.sh:481` хардкодит `AGENTS.md`, хотя `Claude Code` и `Gemini CLI` (подтверждено и `archcore init`, и `graphify install`) используют `CLAUDE.md` и `GEMINI.md`.
4. **Несовпадение путей скиллов и MCP-форматов:** не-TRAE адаптеры кладут скиллы в `.ai-sdlc/skills/`, хотя реальные хосты и `graphify install` ищут их в `.codex/skills/` (`.agents/skills/`), `.opencode/skills/`, `.pi/skills/`, `.claude/skills/`, `.gemini/skills/`. Режим `merge-toml` для проектных TOML-конфигов отсутствует.
5. **Операционные входы под TRAE:** `PROMPT.md`, `ONBOARDING.md`, `CHECKLIST.md` и `template/skill/ai-sdlc-bootstrap/SKILL.md` написаны с формулировками под TRAE (`~/.trae/skills/`, `.trae/mcp.json`, «открой в TRAE»).

### Сводная таблица по хостам

| Хост | Статус в `hosts.conf` | Что мешает сейчас | Что улучшить |
|---|---|---|---|
| **TRAE** | `reference` | `alwaysApply`/Praxis/`.trae/specs` протекают в общее ядро; `archcore init --agent trae` не поддерживается CLI (`v0.15.9`). | Вынести TRAE-frontmatter и Praxis-привязку на уровень адаптера/профиля; обновить `PROMPT.md`/`CHECKLIST.md` на токены. |
| **Codex (OpenAI)** | `verify` | `HOST_SKILLS_DIR=.ai-sdlc/skills` расходится с `.codex/skills`/`.agents/skills` (включая `graphify`); MCP пишется в `.ai-sdlc/hosts/codex/mcp.config.toml`, а не в `.codex/config.toml` (как делает `archcore init --agent codex-cli`). | Добавить `HOST_MCP_MODE=merge-toml` для `.codex/config.toml`; перенести `HOST_SKILLS_DIR=.agents/skills` (или `.codex/skills`); убрать зависимость от Praxis. |
| **Claude Code** | Отсутствует | Нет адаптера; `bootstrap.sh:481` хардкодит `AGENTS.md` вместо `CLAUDE.md`; правила Claude используют `.claude/rules/*.md` с `paths:` вместо `alwaysApply`; MCP в `.mcp.json`. | Добавить `template/hosts/claude/` (`HOST_AGENTS_FILE=CLAUDE.md`, `HOST_RULES_DIR=.claude/rules`, `HOST_SKILLS_DIR=.claude/skills`, `HOST_MCP_PATH=.mcp.json`, `HOST_MCP_MODE=merge-json`, `HOST_SUBAGENTS=yes`, `HOST_RULE_FRONTMATTER=claude`). |
| **opencode** | `verify` | `opencode.json.tmpl:4-5` ссылается на `{{NEUTRAL_ROOT}}/rules/` вместо `{{RULES_DIR}}/`, грузит conditional `sdlc-gates.md` постоянно; падает на JSONC и затирает строковый `instructions` (A07); скиллы в `.ai-sdlc/skills/` вместо `.opencode/skills/`. | Исправить шаблон на `{{RULES_DIR}}/sdlc-core.md`; перенести `HOST_SKILLS_DIR=.opencode/skills`; добавить поддержку JSONC или fail-first диагностику. |
| **Gemini** | Отсутствует | Нет адаптера; Gemini CLI читает `GEMINI.md` и `.gemini/settings.json` (`mcpServers` + хуки, подтверждено `archcore init` и `graphify install`). | Добавить `template/hosts/gemini/` (`HOST_AGENTS_FILE=GEMINI.md`, `HOST_RULES_DIR=.ai-sdlc/rules`, `HOST_SKILLS_DIR=.gemini/skills`, `HOST_MCP_PATH=.gemini/settings.json`, `HOST_MCP_MODE=merge-json`, `HOST_MCP_JSON_KEY=mcpServers`). |
| **PI** | `verify` | Смешаны роли хоста и заготовки нового хоста; `HOST_MCP_MODE=write-file` перезаписывает свой `README.md` (с нерендеримыми `<ARCHCORE_BIN>`); `graphify` ставит скилл в `.pi/skills/` и не трогает `AGENTS.md`. | Отделить `generic` от `pi`; перенести `HOST_SKILLS_DIR=.pi/skills` (или `.agents/skills`); перевести `HOST_MCP_MODE=none` до верификации формата MCP в PI. |
| **Generic-агент** | Отсутствует | Нет адаптера с `HOST_MCP_MODE=none`; `bootstrap.sh:89-91` требует `archcore` в `PATH` даже без MCP. | Добавить `template/hosts/generic/` (`HOST_AGENTS_FILE=AGENTS.md`, `HOST_NEUTRAL_ROOT=.ai-sdlc`, `HOST_RULES_DIR=.ai-sdlc/rules`, `HOST_SKILLS_DIR=.agents/skills`, `HOST_MCP_MODE=none`) и проверять `archcore` в `PATH` только при `HOST_MCP_MODE != none`. |

### Конкретные правки (файл + суть)

1. `bootstrap.sh`: добавить `HOST_AGENTS_FILE` (дефолт `AGENTS.md`), `HOST_RULE_FRONTMATTER` (`trae` | `claude` | `none`), `HOST_MCP_MODE=merge-toml`, `HOST_DOC_ROOT_CANDIDATES` (убрать жёсткий `.trae/specs`), проверять `archcore` только при `HOST_MCP_MODE != none`.
2. `template/hosts/hosts.conf` + `template/hosts/{claude,gemini,generic}/`: завести недостающие адаптеры и перенести `HOST_SKILLS_DIR` для `codex`/`opencode`/`pi` на реальные каталоги хостов; исправить `template/hosts/opencode/opencode.json.tmpl:4-5` (`{{RULES_DIR}}/sdlc-core.md`).
3. `template/rules/sdlc-core.md`, `template/rules/sdlc-gates.md`, `template/agents-sdlc-block.md`, `template/skill/egm-review/SKILL.md`, `template/spec-package/evidence-bundle.md`: отвязать общий цикл triage/review от TRAE-плагина Praxis (`using-praxis` / `praxis-review` / `praxis:review`) и ссылок на `.trae/specs`.
4. `template/tools/sdd_audit.py:54`: убрать хардкод `.trae/specs` из `DEFAULT_ROOTS` (либо вынести как legacy fallback), использовать `.as_posix()` (A09).
5. `template/skill/ai-sdlc-bootstrap/SKILL.md`, `PROMPT.md`, `ONBOARDING.md`, `CHECKLIST.md`: заменить TRAE-ориентированные пути и формулировки на host-нейтральные токены и `<PATH_TO_AI_SDLC>`.

## 5. Проверки

Все запуски выполнены в одноразовых песочницах (Linux-контейнер `ai-sdlc-audit:local` при `--network none`, непривилегированный пользователь `auditor`, и Windows-окружение) по коммиту `3efb946947c0e1836b72446e8aa3e686cc4629bc`.

| Команда | Результат |
|---|---|
| `make test` (в `ai-sdlc-audit:local`, `uid=1000`, `archcore v0.15.9` в `PATH`) | **PASS** (`exit=0`): `Ran 116 tests in 8.631s — OK` (все 116 тестов прошли без пропусков, включая POSIX-тесты FIFO, симлинков, hardlink, `chmod 000` и `MakeTests`). На Windows нативно `make test` падает (`exit=2`, `SHELL := /bin/bash`). |
| `make verify` (в `ai-sdlc-audit:local` с реальным `archcore v0.15.9`) | **PASS** (`exit=0`): `OK: dry-run чист`, `apply + baseline commit`, `OK: идемпотентно`, распечатано итоговое дерево (31 управляемый файл + `.github/workflows/ai-sdlc-gates.yml`). |
| `make audit REPO=/tmp/kit` (в `ai-sdlc-audit:local` и на Windows с `SHELL` Git Bash) | **PASS** (`exit=0`): `документов: 26; требований: 0; связей: 0; trace completeness: <нет требований>; orphan-требования (0): <нет>; orphan-документы (0): <нет>; по статусу: {'draft': 1, '<none>': 25}; по lifecycle: {'<none>': 26}; коммитов, затрагивающих документацию: 9`. |
| `make lint` (в `ai-sdlc-audit:local` со `ShellCheck 0.10.0` и на Windows со `ShellCheck 0.11.0`) | **PASS** (`exit=0`): `OK: shellcheck`. |
| `bash -n bootstrap.sh` (Linux Docker & Git Bash) | **PASS** (`exit=0`, без вывода). |
| `git diff --check` (Linux Docker & Windows) | **PASS** (`exit=0`, без вывода). |
| `./bootstrap.sh --repo /tmp/dryrun-repo --dry-run` (в `ai-sdlc-audit:local` с реальным `archcore v0.15.9`) | **PASS** (`exit=0`, создано `0` файлов; дословный вывод ниже). |
| Повторный apply на чистой песочнице (в `ai-sdlc-audit:local`) | **PASS** (`trae`, `codex`, `opencode`, `pi`: `apply1=0`, `apply2=0`, `git status --porcelain` пуст; повторный `bootstrap.sh` после `archcore init --yes` и `--agent opencode`/`codex-cli` тоже `exit=0` и `unchanged`). |
| `python3 -m py_compile template/tools/sdd_audit.py template/tools/web-legacy-scan.py` (Linux Docker & Windows) | **PASS** (`exit=0`, без вывода). |
| Реальные CLI `archcore v0.15.9` и `graphify 0.9.121` (песочницы `--network none`) | `archcore status` (exit=0, 5 тег-предупреждений), `archcore check` (`draft_cited_by_code: 1` на спеке MWG), `archcore mcp` (`initialize` + `tools/list` 11 инструментов + `create_document`/`update_document`/`add_relation`/`list_relations` — выявлена A04), `graphify install --profile algoinsight` (`trae`/`codex`/`opencode`/`pi`: `apply1=0`, `apply2=0`, `git status` пуст, но двойной `updated` в stdout по A05 и расхождение путей скиллов по A08). |

### Дословный вывод `bootstrap.sh --dry-run` (`ai-sdlc-audit:local`, `archcore v0.15.9`)

```text
Репозиторий:  /tmp/dryrun-repo
Хост:         trae
Проект:       dryrun-repo
DOC_ROOT:     <не найден — нейтральная формулировка>
Baseline:     <по умолчанию MWG>
Профиль:      <нет>
archcore:     /usr/local/bin/archcore
Режим:        dry-run
with-ci:      0

[dry-run] Бэкап состояния A: /tmp/dryrun-repo/.sdlc-backup-A
[dry-run] created   /tmp/dryrun-repo/.trae/rules/sdlc-core.md
[dry-run] created   /tmp/dryrun-repo/.trae/rules/sdlc-gates.md
[dry-run] created   /tmp/dryrun-repo/.trae/mcp.json
[dry-run] created   /tmp/dryrun-repo/.trae/ai-sdlc/playbooks/README.md
[dry-run] created   /tmp/dryrun-repo/.trae/ai-sdlc/playbooks/android.md
[dry-run] created   /tmp/dryrun-repo/.trae/ai-sdlc/playbooks/ios.md
[dry-run] created   /tmp/dryrun-repo/.trae/ai-sdlc/playbooks/kotlin-jvm.md
[dry-run] created   /tmp/dryrun-repo/.trae/ai-sdlc/playbooks/node.md
[dry-run] created   /tmp/dryrun-repo/.trae/ai-sdlc/playbooks/python.md
[dry-run] created   /tmp/dryrun-repo/.trae/ai-sdlc/playbooks/web.md
[dry-run] created   /tmp/dryrun-repo/.trae/ai-sdlc/agents/egm-comprehension.md
[dry-run] created   /tmp/dryrun-repo/.trae/ai-sdlc/agents/egm-critic.md
[dry-run] created   /tmp/dryrun-repo/.trae/ai-sdlc/agents/egm-readiness.md
[dry-run] created   /tmp/dryrun-repo/.trae/ai-sdlc/agents/egm-zoom-out.md
[dry-run] created   /tmp/dryrun-repo/.trae/ai-sdlc/spec-package/README.md
[dry-run] created   /tmp/dryrun-repo/.trae/ai-sdlc/spec-package/SPEC.tmpl.md
[dry-run] created   /tmp/dryrun-repo/.trae/ai-sdlc/spec-package/evidence-bundle.md
[dry-run] created   /tmp/dryrun-repo/.trae/ai-sdlc/spec-package/observation-loop.md
[dry-run] created   /tmp/dryrun-repo/.trae/ai-sdlc/spec-package/security-checklist.md
[dry-run] created   /tmp/dryrun-repo/.trae/ai-sdlc/spec-package/traceability.md
[dry-run] created   /tmp/dryrun-repo/.trae/ai-sdlc/contracts/README.md
[dry-run] created   /tmp/dryrun-repo/.trae/ai-sdlc/context/compilation.md
[dry-run] created   /tmp/dryrun-repo/.trae/ai-sdlc/metrics/sdd-metrics.md
[dry-run] created   /tmp/dryrun-repo/.trae/ai-sdlc/hosts/README.md
[dry-run] created   /tmp/dryrun-repo/.trae/ai-sdlc/hosts/hosts.conf
[dry-run] created   /tmp/dryrun-repo/.trae/ai-sdlc/tools/sdd_audit.py
[dry-run] created   /tmp/dryrun-repo/.trae/ai-sdlc/tools/web-legacy-scan.py
[dry-run] created   /tmp/dryrun-repo/.trae/ai-sdlc/tools/README.md
[dry-run] created   /tmp/dryrun-repo/.trae/skills/egm-review/SKILL.md
[dry-run] created   /tmp/dryrun-repo/AGENTS.md
[dry-run] created   /tmp/dryrun-repo/.gitignore

Dry-run завершён. Изменения не применялись.
```

## 6. Ограничения

- **Живые IDE/CLI-сессии агентных хостов:** реальные клиентские приложения TRAE, Codex CLI, Claude Code, OpenCode, Gemini CLI и PI не запускались; поведение хостов и их MCP-клиентов оценивалось по конфигам `template/hosts/`, коду kit, а также по фактическим генераторам конфигов `archcore v0.15.9` (`init --agent`) и `graphify 0.9.121` (`install --platform`).
- **macOS (`darwin`) и удалённый GitHub CI/branch protection:** прогон выполнен в Linux-песочнице (`x86_64`) и на Windows; macOS-специфика (например, кейсы симлинков `/var` → `/private/var`), удалённые GitHub Actions workflows, `gh api` branch protection и внешние HTTP-ссылки (`developer.chrome.com/docs/modern-web-guidance`, ссылки в `sdd-methodology.md`) в этой проверке не запускались.
- **Сетевые инструменты (`archify`, `ocr`):** внешние опциональные инструменты Фазы 2 / Gate 5 (`archify`, `open-code-review`) не устанавливались и не проверялись в рантайме.
