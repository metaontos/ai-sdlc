[English](CHANGELOG.md) | **Русский**

# Changelog

Формат: [Keep a Changelog](https://keepachangelog.com/ru/1.1.0/).
Версионирование: [SemVer](https://semver.org/lang/ru/).

## [Unreleased]

## [0.2.0] - 2027-01-01

### Added

- **Режим `lite` (экспериментальный).** `bootstrap.sh --mode full|lite`: `lite` ставит одно
  правило процесса и короткий managed-блок для небольших проектов с одним владельцем.
  Режим хранится в `manifest.json` (поле `mode`), меняется в обе стороны с удалением только
  неизменённых файлов. Содержимое установки `full` прежнее. Если рядом с `full` лежит
  собственный `ai-sdlc-lite.md`, установщик теперь откажет. Решение — `D-k47`.
- **Open-source инфраструктура.** Лицензия MIT (`LICENSE`); `CONTRIBUTING.md`,
  `CODE_OF_CONDUCT.md` (Contributor Covenant 2.1), `SECURITY.md`; шаблоны issue
  (`.github/ISSUE_TEMPLATE/`), форма PR (`.github/PULL_REQUEST_TEMPLATE.md`); CI-workflow
  `.github/workflows/ci.yml` (job `gates`: `make test` + `make lint`) и release-контур
  (`.github/release.yml`, `.github/workflows/release.yml` — релиз по тегу `vX.Y.Z` со
  сверкой `VERSION` и заметками из этого CHANGELOG). README пополнен бейджами и разделом
  «Как участвовать»; решение — `D-k46`.
- **Зафиксирована граница: внешний генеративный UI.** Референс
  `docs/reference/open-intelligent-ui.md` фиксирует, почему рантайм генеративного интерфейса
  `wzc520pyfm/open-intelligent-ui` не встраивается в контур, что именно он нарушил бы и как
  подключать его точечно на уровне проекта. Решение — `D-k48`.
- **Двуязычное устанавливаемое содержимое.** Файлы из `template/` теперь английские по умолчанию:
  `bootstrap.sh` ставит `NAME.md`, а русский исходник хранится рядом в ките как `NAME.ru.md`.
  Страницы с переключателем (плейбуки, персоны, spec-package, contracts, context, metrics, hosts,
  tools) ставят русский дубль рядом с английским; правила, `SKILL.md`, `SPEC.tmpl.md` и блоки
  инструкций ставятся только на английском, а русский исходник лежит рядом с английским файлом
  либо, когда он не должен ставиться, в подкаталоге `_ru/`. Вывод установщика остаётся на русском.

## [0.1.0] - 2026-11-30

### Added

- Регрессионные тесты установщика и аудитора (`make test`), без сторонних Python-зависимостей.
- Переносимый kit внедрения AI-SDLC: `bootstrap.sh`, шаблоны TRAE-правил,
  managed-блок `AGENTS.md`, шаблон `.trae/mcp.json`.
- Polyglot-плейбуки (`python`, `node`, `ios`, `android`, `kotlin-jvm`).
- Шаблоны CI и branch protection.
- TRAE-skill `ai-sdlc-bootstrap`.
- Методичка, runbook онбординга, готовый промпт, чек-лист приёмки и baseline-решения.
- **Goldfish-слой (design gate):** skill `egm-review` — пре-код дизайн-ревью
  драфта спецификации роем изолированных read-only субагентов-персон. Четыре
  personas: `egm-zoom-out`, `egm-comprehension`, `egm-critic`, `egm-readiness`.
  Кладутся в `{{NEUTRAL_ROOT}}/agents/`. Порядок ревью — skill в
  `{{SKILLS_DIR}}/egm-review/`.
- Профильный механизм `bootstrap.sh --profile NAME`: наложение правил из
  `template/profiles/<NAME>/rules/*.md`, значения по умолчанию `DOC_ROOT_DEFAULT`
  и `RUN_GRAPHIFY_INSTALL` из `profile.conf`, fail-first при неизвестном профиле.
- Профиль `algoinsight` (семейство TheALGOinsight: bricks/prediction/engine):
  locus `docs/spec/<slug>/README.md`, `topology=multi-module` для нескольких
  репозиториев, авто-`graphify install`.
- **Агент-агностичный слой хостов:** контракт хоста (6 возможностей) и адаптеры
  `template/hosts/<NAME>/host.conf`; реестр `hosts.conf`; флаг `bootstrap.sh --host NAME`
  (`trae` по умолчанию; `codex`/`opencode`/`pi` — статус `verify`). Каноническое содержимое
  кладётся в нейтральный корень (`HOST_NEUTRAL_ROOT`); правила адресуются через
  токены `{{NEUTRAL_ROOT}}`/`{{RULES_DIR}}`/`{{SKILLS_DIR}}`.
- **Канонический пакет спецификации** (`template/spec-package/`): состав артефактов
  (`SPEC`/`PLAN`/`DESIGN`/`RESEARCH`/`EVIDENCE`/`TRACE`), шкала статусов
  `draft → review → approved → implemented → verified → superseded` (+ `rejected`),
  шаблон `SPEC.tmpl.md`, стадия **Convergence**.
- **Трассируемость** (`spec-package/traceability.md`): типизированные связи
  (`satisfies`/`refines`/`implements`/`verifies`/…), матрица, orphan-детект, blast radius.
- **Evidence bundle** (`spec-package/evidence-bundle.md`): единый артефакт доказательств
  на гейт, «проверка проверяющего».
- **Security/privacy/licensing checklist** (`spec-package/security-checklist.md`).
- **Observation loop** (`spec-package/observation-loop.md`): `delivery → observe → feedback →
  drift` (spec-drift / observation-drift / temporal-drift).
- **Контракты ролей и субагентов** (`template/contracts/`): input/output/reads/writes/
  may/must-not/failure + плоскости.
- **Компиляция контекста** (`template/context/compilation.md`): сборка контекста по scope.
- **Метрики SDD** (`template/metrics/sdd-metrics.md`) и read-only инструмент
  `template/tools/sdd_audit.py` (`--trace`/`--metrics`/`--json`); цель `make audit REPO=...`.
- **Интеграция Modern Web Guidance (MWG)** для web-разработки: playbook
  `template/playbooks/web.md` (точка входа web-задач, канал guidance на канонический
  источник), токен `{{BASELINE_TARGET}}` (флаг `--baseline-target`, дефолт
  `Widely available`), advisory-инструмент `template/tools/web-legacy-scan.py`
  (read-only скан legacy-практик) и привязка Baseline в managed-блоке `AGENTS.md`
  и `rules/sdlc-core.md`. Покрытие — `tests/test_round8_audit.py`.
- **Переносимость на не-TRAE хосты** (аудит A08, раздел 4): адаптеры `claude`
  (`CLAUDE.md`), `gemini` (`GEMINI.md`) и `generic`; режим MCP `merge-toml`
  (проектные TOML-конфиги); ключи адаптера `HOST_AGENTS_FILE`, `HOST_RULE_FRONTMATTER`,
  `HOST_DOC_ROOT_CANDIDATES`; реестр `HOSTS="trae codex opencode pi claude gemini generic"`.
- **Промпт внешнего аудита** (`AUDIT-PROMPT.md`): самодостаточный блок для Claude,
  ChatGPT и Gemini — что читать, какие проверки запускать в песочнице, проверяемые
  инварианты ядра, требование оценить универсальность kit для разных агентов
  разработки (TRAE, Codex, Claude Code, opencode, Gemini, PI) и единый формат
  отчёта (`BLOCK`/`FIX`/`NIT`, серьёзность, воспроизведение, рекомендация).
- **Drift-проверка управляемого контента** (D-k36): `bootstrap.sh` пишет
  детерминированный реестр `{{NEUTRAL_ROOT}}/manifest.json` (SHA-256 на момент установки;
  виды `copy` и `managed-block`), а read-only инструмент `template/tools/toolkit-drift.py`
  сравнивает с ним фактическое содержимое (`ok`/`drift`/`missing`/`missing-block` + advisory
  `untracked`). Сравнение идёт с установленным содержимым, а не с повторным рендером,
  поэтому смена `DOC_ROOT` не даёт ложного дрейфа. Код `0` — advisory, `1` — при `--strict`
  и дрейфе, `2` — ошибка аргументов/окружения; цель `make drift REPO=...`. Покрытие —
  `tests/test_round11_drift.py`.
- **Ratchet структурного долга** (D-k37): read-only инструмент
  `template/tools/debt-ratchet.py` считает два агрегата (`oversized-file` — число
  исходников длиннее порога строк; `debt-marker` — число меток `TODO`/`FIXME`/`HACK`/`XXX`)
  и сравнивает с хранимым бюджетом `{{NEUTRAL_ROOT}}/debt-budget.json`. Рост сверх бюджета
  блокирует гейт при `--strict` (код `1`); явный `--write-budget` атомарно записывает бюджет
  и берёт `min` с текущим, поэтому уровень может **только снижаться**. Код `0` — advisory,
  `2` — ошибка аргументов/окружения; цель `make debt REPO=...`. Покрытие —
  `tests/test_round12_debt.py`.
- **Линт канонической документации** (D-k38): read-only инструмент
  `template/tools/docs-lint.py` линтует Markdown нейтрального корня по четырём правилам —
  `broken-link` (локальная ссылка не разрешается), `unrendered-token` (имя из контракта
  `TOKENS` осталось не отрендеренным), `unknown-token` и `malformed-token` (одиночный `{{`).
  Ссылки резолвятся от каталога файла; строки в fence-блоках не сканируются на ссылки, токены
  — сканируются везде. Код `0` — advisory, `1` — при `--strict` и находках, `2` — ошибка
  аргументов/окружения; цель `make docs-lint REPO=...`. Покрытие —
  `tests/test_round13_docs_lint.py`.
- **Классификация риска ревью** (D-k39): read-only инструмент
  `template/tools/review-risk.py` раскладывает изменённые файлы по уровням
  `low`/`medium`/`high`/`critical` (таксономия «последствия · охват · восстановление ·
  неопределённость · полномочия») по 13 path-правилам и 3 content-правилам (по добавленным
  строкам диффа). Уровень файла — максимум по сработавшим сигналам, размер диффа риск не
  определяет. Набор изменений берётся из `git diff --name-status -M BASE` (или явных
  `--path`). Код `0` — advisory, `1` — при `--strict` и достижении порога `--fail-on`,
  `2` — ошибка аргументов/окружения; цель `make risk REPO=...`. Покрытие —
  `tests/test_round14_risk.py`.
- **Golden/differential-фикстуры портируемости хостов** (D-k40): эталонная раскладка
  каждого хоста реестра (`tests/fixtures/host-layout.json`, схема `ai-sdlc.host-layout.v1`)
  и матрица эквивалентности (`tests/fixtures/host-equivalence.json`, схема
  `ai-sdlc.host-equivalence.v1`). Differential-инварианты: канонический набор управляемых
  артефактов одинаков по составу у всех хостов, а `rules/` лежит в нейтральном корне тогда
  и только тогда, когда `HOST_RULES_DIR` — подкаталог `HOST_NEUTRAL_ROOT`. Обновление —
  `AI_SDLC_UPDATE_FIXTURES=1 … -p 'test_round15_*.py'`. Покрытие —
  `tests/test_round15_hosts_golden.py`.
- **Индекс скиллов** (D-k41): read-only инструмент `template/tools/skill-index.py` выводит
  каталог скиллов из файловой системы (скилл — каталог с `SKILL.md`) и выдаёт
  advisory-рекомендации `KEEP`/`REVIEW`/`MERGE_CANDIDATE`/`REMOVE_CANDIDATE` по фиксированному
  списку правил (frontmatter/описание, oversized, внешний без лицензии, дубликаты, заглушка).
  Код `0` — advisory, `1` — при `--strict` и не-`KEEP` рекомендации, `2` — ошибка аргументов/
  окружения; цель `make skills REPO=...`. Покрытие — `tests/test_round16_skills.py`.
- **Single-call сборка контекста** (D-k42): read-only инструмент
  `template/tools/context-pack.py` собирает явно заданные источники в один блок по scope
  (`trivial`/`small`/`standard`/`complex`/`debug`/`onboard`) с фиксированным порядком
  плоскостей `knowledge`/`execution`/`verification`, маркерами `ai-sdlc-context` и строкой
  фиксации `context: scope=…, sources=[…], graph=on|off`. Плоскость вне scope и неполный
  scope отклоняются, превышение лимита (262 144 байт) — `CONTEXT_TOO_LARGE` (текст не
  усекается). Коды `0`/`1`/`2`/`3`/`4` (по образцу локус-ADR-012); цель
  `make context REPO=... SCOPE=...`. Покрытие — `tests/test_round17_context.py`.
- **Версионирование kit** (A21): файл `VERSION` (`0.1.0`) и манифест schema 2 с полями
  `kit_version`/`kit_commit`; артефакты манифеста сливаются по ключу `host`, поэтому
  совместная установка нескольких хостов с общим нейтральным корнем не затирает записи (A06).
- Документация границы с внешними memory-слоями: **Hindsight** (`hindsight.ai/oss`) описан как
  внешний опциональный слой вне инвариантов ядра — `template/hosts/README.md` («Внешние
  опциональные слои») и `ONBOARDING.md` («Вне scope ядра»); решение — `D-k44`.
- Документация границы с внешними дизайн-скиллами: **UI UX Pro Max** (`uupm.cc`, MIT) описан
  как внешний компаньон к web-плейбуку, вне инвариантов ядра; помех
  `toolkit-drift`/`debt-ratchet`/`docs-lint` не создаёт; решение — `D-k45`.

### Changed

- Обязательный workflow пополнен design gate: `design → Goldfish-ревью →
  утверждение спецификации → plan → ...` (`sdlc-core.md`, `agents-sdlc-block.md`,
  `METHODOLOGY.md`).
- Разграничены `egm-review` (пре-код, по спеке) и review-skill хост-агента (пост-код, по диффу).
- `METHODOLOGY.md` дополнена разделами «Профили» (§11) и «Опционально: Impeccable» (§12).
- `sdlc-gates.md` расширен до **девяти** gate-точек (spec approval, convergence,
  security/privacy/licensing, observation); evidence bundle обязателен на
  design/implement/review/security/release.
- `bootstrap.sh` переписан под `--host`: раскладка из `host.conf`, три режима MCP
  (`merge-json`/`write-file`/`none`), fail-first для неизвестного хоста; каноническое
  содержимое (playbooks/agents/spec-package/contracts/context/metrics/hosts/tools) —
  в нейтральный корень.
- Правила (`sdlc-core.md`), managed-блок `AGENTS.md`, skill `egm-review` и профиль
  `algoinsight` переведены на host-нейтральные токены (`{{NEUTRAL_ROOT}}` и др.).
- `Makefile` — новая цель `audit`; `README.md` — разделы про `--host`, нейтральный корень
  и новый состав kit.
- Монография SDD перенесена `docs/reference/Spec-Driven Development  …md` →
  `docs/methodology/sdd-methodology.md` (чистое имя без пробелов); README и `METHODOLOGY.md`
  получили перекрёстные ссылки, а `docs/reference/` зарезервировано под внешние материалы
  (D-k24).
- Унифицировано расположение MCP-шаблонов: `template/mcp.json.tmpl` →
  `template/hosts/trae/mcp.json.tmpl` (шаблон всегда внутри каталога хоста). `bootstrap.sh`
  валидирует `HOST_MCP_TEMPLATE` **до** любых записей при `HOST_MCP_MODE != none` (D-k15).

### Removed

- Kit `algoinsight-sdlc` консолидирован в `ai-sdlc`; его специфика перенесена в
  профиль `--profile algoinsight`. Remote `TheALGOinsight/algoinsight-sdlc` архивирован.
- staging-артефакты сборки кита (`docs/staging/**`) удалены как временные; решения
  зафиксированы в `DECISIONS.md` (D-k1..D-k24).
- Рабочие отчёты аудита (`audit-*.md`, 9 файлов: `audit-repeat/round3/round4/round5-2026-10-30.md`,
  `audit-external-gemini[-round2/round3]-2026-11-27.md`, `audit-self-2026-11-27/28.md`)
  удалены как исторические: kit на них не ссылается (нет в
  «Составе» README, не используются кодом и тестами), а сводка раундов остаётся в этом
  CHANGELOG и в истории git.

### Fixed

- Закрыты A01–A21 пятого внешнего аудита (2026-11-30, объект `58f9a84`;
  0 BLOCK / 13 FIX / 8 NIT): файловый аудит читает `doc_root` из `manifest.json`, а
  правила передают `--docs-root {{DOC_ROOT}}` (A01); `review-risk.py` охватывает
  неотслеживаемые файлы и сравнивает с пустым деревом при отсутствии коммитов (A02),
  а пути читает без C-экранирования (`core.quotePath=false`, `--name-status -z`) (A03);
  `debt-ratchet.py` берёт порог `--max-lines` из бюджета, отклоняет `--write-budget` с
  другим порогом и пишет бюджет атомарно с правами `0644` (A04/A05) — инвариант read-only
  сужен явным исключением `--write-budget` в `AUDIT-PROMPT.md`/`README.md`/
  `tools/README.md`; манифест сливает артефакты по хосту (A06); шесть новых инструментов
  привязаны к шагам workflow, Gate 5/8, CI-шаблону и перечням runbook/cheat-sheet/
  `AUDIT-PROMPT.md` (A07); `context-pack.py` отклоняет секретные источники и собственные
  маркеры, поддерживает scope `vague` и единую политику симлинков (A08/A09);
  `--host generic --profile algoinsight` пропускает graphify без платформы с
  предупреждением (A10); адаптеры объявляют `HOST_TRIAGE_SKILL`/`HOST_REVIEW_SKILL` (A11);
  нормативная спека kit получила ID клауз (R-001…R-010, Q-001…Q-004) и полную трассировку
  (A12); устранены расхождения docs↔код (`D-k39` — 12 правил, `D-k41` — авто-корень «весь
  репозиторий», `--graph` = карта кода) (A13); `docs-lint.py` разбирает `<…>`-цели и
  reference-style определения, fence закрывается тем же символом (A14); в инструкцию
  добавления хоста добавлен шаг регенерации golden-фикстур (A15); в runbook описана
  хост-специфичная активация MCP — одобрение project-scope `archcore` в Claude Code,
  `opencode service stop`, перезапуск сессии gemini/codex (A16); пустой `DOC_ROOT`
  рендерится как `<не задан>`, несуществующий путь и обратные слэши отклоняются (A17);
  сообщение об ошибке не винит неприсланный `--project-name` (A18); пропуск TOML-валидации
  на Python < 3.11 озвучивается предупреждением (A19); эвристики `review-risk.py` уточнены
  (`destructive-migration` — только каталоги миграций, заголовки патча — после `diff --git`)
  (A20).
- Закрыты D01–D03 четвёртого внешнего аудита (2026-11-29): `web-legacy-scan.py`
  отклоняет `--path`, попадающий в репозиторий через внешний симлинк-каталог (D01);
  `graphify`-guard в `bootstrap.sh` ограничивает хост-специфичные ветки
  (`.codex`/`.opencode`) текущей платформой, поэтому установка второго хоста
  в тот же репозиторий (`codex → trae`) не «пропускается» ложно (D02, покрыто
  регрессионным тестом); фикстура `test_trace_type_in_meta_is_recognized` больше
  не содержит заголовок `# Trace links`, так что тест действительно проверяет
  распознавание `type: trace` из `# Meta` (D03). Покрытие — 154 теста.
- Закрыты C01–C05 третьего внешнего аудита (2026-11-27): `NoMcpHostTests.env_without_archcore`
  больше не зависит от раскладки `PATH` — при общем каталоге `python3`/`git` и `archcore`
  нужные бинарники возвращаются шим-каталогом (C01); `web-legacy-scan.py` отклоняет
  симлинк-путь и при абсолютном `--path`/алиасе `--repo`, и находит однострочный
  `<script>var …;</script>` (C02); `graphify`-guard проверяет целевые артефакты установки
  вместо `grep` по MCP-конфигу (C03); `parse_meta` печатает путь файла в ошибке и вырезает
  HTML-комментарии только вне fenced-примеров (C04); устранена хронологическая неточность
  счётчика тестов (C05). Покрытие — 153 теста.
- Закрыты B01–B08 второго внешнего аудита (2026-11-27): режим `HOST_MCP_MODE=merge-toml`
  (`--host codex`) экранирует TOML-строки общим хелпером, валидирует входной и итоговый
  TOML через stdlib `tomllib` (с деградацией на Python < 3.11), матчит managed-маркеры
  только целыми строками и отвергает конфликтующую таблицу `[mcp_servers.archcore]` и
  поглощение верхнеуровневых ключей — fail-first (B01); `apply_rule_frontmatter` для
  `claude` опускает пустой `paths:` и применяется к профильным правилам (B02); парсер
  `# Meta` вырезает HTML-комментарии целиком, не глотает битые значения и учитывает
  `type:` из `# Meta` (B04); `web-legacy-scan.py` проверяет симлинки на каждом префиксе
  `--path`, сканирует JS/CSS в `.html`/`.htm` только внутри `<script>`/`<style>` и
  единообразно фиксирует FIFO (B05); синхронизированы каноническая спека `.archcore/web/`
  (status `accepted`, `# Meta`, `# Trace links`), `METHODOLOGY.md` (convergence,
  `merge-toml`, статусы), `CHECKLIST.md`, `ONBOARDING.md`, skill `ai-sdlc-bootstrap`,
  `DECISIONS.md` (обновлены D-k15/D-k16, добавлена D-k35) и курс (B06); устранён дрейф
  `.gemini/settings.json.graphify-bak`, литерал `AGENTS.md` в managed-блоке и
  `HOST_DOC_ROOT_CANDIDATES` для `trae` (B07); уточнены статусы Archcore
  `draft`/`accepted`/`rejected` (B08). Добавлены регрессии `tests/test_round10_audit.py` и
  динамическое чтение `template/hosts/hosts.conf` в тестах раскладок (B03). Покрытие — 146 тестов.
- Закрыты A01–A13 внешнего аудита (2026-11-27) и раздел 4 «универсальность для разных
  агентов»: отказ на HTML-маркеры `<!-- -->` в значениях токенов (A01, BLOCK); единое
  разбиение строк и отказ на C1/Unicode-разделителях (A02); валидация `--baseline-target`
  по допустимому набору Baseline с перечислением значений (A03); соответствие контрактов
  реальному `archcore v0.15.9` — `id:`/`lifecycle:` в секции `# Meta`, обязательный
  lowercase-kebab `filename`, алиасы связей `depends_on`/`rel:*`, тип `evidence`, список
  11 MCP-инструментов (A04); единственная запись `sdlc-core.md` при `--profile` без
  ложного бэкапа (A05); fail-first при отсутствующем значении флага и строгая проверка
  `--host` без regex-интерпретации (A06); `merge-json` не перезаписывает не-списочный
  union-ключ и отвергает JSONC (A07); host-агностичное ядро и адаптеры не-TRAE хостов
  (A08); переносимость аудиторов через `.as_posix()` и требование POSIX-окружения для
  `Makefile` (A09); синхронизация порядка стадий (Convergence перед Verification/Review),
  словаря TRACE, таблицы 9 гейтов и формулировки `--doc-root` (A10); актуализация
  `DECISIONS.md` (D-k2/D-k29), справочных списков MWG и ссылок курса (A11); учёт
  `scanned`/`inconclusive`, политика симлинков `--path` и скан inline JS/CSS в `.html`
  (A12); персональный путь → `<PATH_TO_AI_SDLC>`, `__pycache__/` в `.gitignore` (A13).
  Добавлены регрессии `tests/test_round9_audit.py` (всего 128 тестов).
- Устранены расхождения в этой записи (раунд 8): снято противоречие о числе
  gate-точек (`sdlc-gates.md` — девять, не «пять») и Goldfish-запись приведена
  к host-нейтральным токенам вместо trae-специфичных путей.
- Закрыты F01–F03 очередного аудита: не-UTF-8 содержимое управляемых файлов
  (`AGENTS.md`, `.gitignore`, генерируемые правила, существующий MCP-конфиг) даёт чистый
  fail-first отказ без traceback и без частичных записей; итоговый план `created/updated`
  печатается только после фактического применения, поэтому отказ не оставляет ложных строк;
  токен `{{DOC_ROOT}}` отдаёт чистый путь — `locus:` в шаблоне спецификации больше не
  оборачивается в markdown-backticks, а проза правил/AGENTS сохраняет обрамление.
  Добавлены 9 регрессий (всего 106 тестов).
- Закрыты E01–E03 очередного аудита: `--profile` ограничен одним компонентом пути с
  обязательным `profile.conf` (значение `..` больше не подхватывает базовые правила как
  профильные и не дублирует инварианты ядра); `--doc-root` обязан быть относительным путём
  внутри репозитория; контракт токенов закреплён тестом — шаблоны ссылаются только на
  объявленные токены. Добавлены 8 регрессий (всего 97 тестов).
- Закрыты D01–D03 повторного аудита: `--with-ci` без шаблона CI-workflow даёт
  fail-first сообщение вместо traceback; `--doc-root`/`--project-name` с control-символами
  (все C0 и `\x7f`), backtick или `{{…}}` отвергаются до записи, не ломая генерируемый
  Markdown; bootstrap сохраняет перевод строк существующих файлов (CRLF остаётся CRLF).
  Рендер шаблонов переведён на единичный проход, чтобы подставленные значения (путь
  репозитория, путь archcore) не сканировались повторно как токены. Добавлены 11 регрессий
  (всего 89 тестов).
- Закрыты C01–C03: установщик и аудитор отвергают FIFO/специальные файлы до открытия;
  парсер различает открывающий и закрывающий Markdown fence, не превращая пример
  в TRACE. Обязательные ресурсы kit проверяются до планирования, пропуск package,
  skill, tools и персон больше не завершается успехом. Unicode-разделители не
  удаляются перед проверкой fence. Добавлены 16 регрессий (всего 78 тестов).
- Закрыты B01–B05 следующего аудита: отказ при hardlink и повреждённых маркерах
  AGENTS, идемпотентный пользовательский суффикс, явная диагностика ошибок обхода
  документации и отказ при вложенных симлинк-каталогах. Пустые корни не превращают
  `documentation_commits` в счётчик всей истории. Исправлено исключение skills
  в лабе 01; добавлены 15 регрессий (всего 62 теста).
- Закрыты A01–A13 повторного аудита: установщик запрещает симлинки в управляемых
  путях, включая бэкап; профиль дополняет ядро, реестр хостов устанавливается,
  платформа Graphify выбирается адаптером.
- Аудитор диагностирует коллизии ID, ошибки чтения/frontmatter и неверные явные
  корни с кодом `2` без частичного отчёта; корректно разбирает комментарии и кавычки.
- Исправлены учебные TRACE-примеры, типизированный запрос branch protection,
  фактическое имя check `gates` и переход от fail-closed CI к настроенному workflow.
- Согласованы зависимости проверок, границы toolkit-managed файлов, read-only
  исключения и определение Lead time (`approved → verified`); добавлены 28 тестов
  повторного аудита (всего 47).
- Исходный `.sdlc-backup-A/` больше не перезаписывается повторным применением.
- `--with-ci` сохраняет настроенный одноимённый workflow вместо замены шаблоном.
- Установщик валидирует план до записи файлов; пути в MCP JSON/TOML экранируются.
- `make verify` и `make lint` возвращают ошибку при провале проверки.
- Файловый TRACE-парсер поддерживает символические ID, области требований по документам
  и дедупликацию связей; учебные примеры не попадают в метрики.
- Без требований completeness = `null`; счётчик коммитов документации назван
  `documentation_commits`, без подмены документированной метрики Spec churn.
