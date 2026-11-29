# Changelog

Формат: [Keep a Changelog](https://keepachangelog.com/ru/1.1.0/).
Версионирование: [SemVer](https://semver.org/lang/ru/).

## [Unreleased]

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
