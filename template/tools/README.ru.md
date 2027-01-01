[English](README.md) | **Русский**

# Инструменты (read-only)

Копируются в целевой репозиторий (`{{NEUTRAL_ROOT}}/tools/`). Все инструменты **ничего не
меняют** — только читают документы и историю git. Единственное исключение — явный флаг
`debt-ratchet.py --write-budget`, который атомарно создаёт
`{{NEUTRAL_ROOT}}/debt-budget.json`; без флага инструмент read-only.

## sdd_audit.py

Аудит трассируемости и метрик SDD.

```bash
python3 {{NEUTRAL_ROOT}}/tools/sdd_audit.py --repo . --trace          # orphan-детект и связи
python3 {{NEUTRAL_ROOT}}/tools/sdd_audit.py --repo . --metrics        # статусы, lifecycle, коммиты docs
python3 {{NEUTRAL_ROOT}}/tools/sdd_audit.py --repo . --trace --metrics --json
python3 {{NEUTRAL_ROOT}}/tools/sdd_audit.py --repo . --docs-root .archcore --docs-root docs/spec
```

Корни документации по умолчанию: `.archcore`, `docs/spec`, `docs`
(берутся существующие). Требуется `python3` (stdlib).

Явные `--docs-root` должны существовать и быть каталогами внутри репозитория.
Repo и roots нормализуются по реальным путям; равнозначные симлинк-алиасы корня
допустимы, документы за пределами repo — нет. Отсутствующие авто-корни допустимы.
Вложенные симлинк-каталоги запрещены, включая внутренние ссылки и циклы;
при необходимости выбери их реальный каталог отдельным `--docs-root`.
Ошибки перечисления подкаталогов не пропускаются. Коллизии ID/областей документов,
ошибки чтения/UTF-8 и невалидная шапка дают код `2`
с путём и причиной в stderr, без частичного JSON-отчёта. Полный отчёт возвращает `0`.
Markdown-входы должны быть обычными файлами (внутренний симлинк на обычный файл
допустим). FIFO и другие специальные типы дают код `2` до чтения, без зависания.

Frontmatter: поддерживаются верхнеуровневые строковые поля, значения без кавычек,
JSON-совместимые двойные кавычки и одинарные кавычки YAML (`''` внутри строки).
Комментарий `#` после значения отделяется пробелом; внутри кавычек `#` сохраняется.
Это не универсальный YAML-парсер: вложенные метаданные не используются в метриках.

Парсер читает объявления требований и явные секции `Trace links` / `TRACE`,
не учебные code blocks и не произвольные упоминания ID. Область ID — документ:
`SPEC-12/R-001`; подробный формат — в `traceability.md`. Граф MCP и существование
кода/тестов напрямую не проверяются.
Fence начинается с не менее трёх backticks или тильд при отступе до трёх пробелов.
Закрытие требует того же символа, не меньшей длины и только пробелов/табуляции после
delimiter; строка с непробельным суффиксом остаётся внутри примера. Backticks в
info-строке backtick-fence запрещены.
Границы строк Markdown — только CR, LF и CRLF; VT/FF/NEL и Unicode-разделители
не удаляются перед проверкой суффикса и не превращают пример в TRACE.

JSON-поле `documentation_commits` считает коммиты выбранных корней документации.
При пустом списке корней оно равно `0`; вся история репозитория не запрашивается.
Оно заменяет прежнее `spec_churn_commits`: это не доля изменений после `approved`
и не метрика Spec churn. При отсутствии требований `trace_completeness` = `null`.

Интерпретация — в `{{NEUTRAL_ROOT}}/spec-package/traceability.md` и
`{{NEUTRAL_ROOT}}/metrics/sdd-metrics.md`. Отчёт носит рекомендательный характер: каждый
orphan либо закрывается, либо объясняется в evidence bundle.

## web-legacy-scan.py

Advisory-скан legacy-практик в web-коде (HTML/JS/TS/CSS и SFC-компоненты).

```bash
python3 {{NEUTRAL_ROOT}}/tools/web-legacy-scan.py --repo .                      # весь репозиторий
python3 {{NEUTRAL_ROOT}}/tools/web-legacy-scan.py --repo . --path src --path public
python3 {{NEUTRAL_ROOT}}/tools/web-legacy-scan.py --repo . --json
```

Список legacy-признаков фиксирован в самом инструменте (`RULES`): устаревшие DOM/JS-API,
презентационные HTML-теги, Application Cache, vendor-префиксы CSS и т.п.
Пропускаются каталоги с ведущей точкой и `node_modules`/`dist`/`build`/`coverage`/`vendor`;
симлинки не разворачиваются — как при обходе дерева, так и для явного `--path`
(симлинк-путь даёт отказ). Явные `--path` должны существовать внутри репозитория.
Файлы `.html`/`.htm` сканируются и по встроенным в них JS/CSS-блокам (как SFC-компоненты).

Отчёт **advisory**: находки не блокируют сборку и возвращают код `0`; код `2` — только
ошибка аргументов/окружения. Нечитаемый артефакт помечается как `inconclusive`
(путь + причина) и не попадает в `scanned`, скан продолжается. Целевой Baseline контура —
см. `{{NEUTRAL_ROOT}}/playbooks/web.md`.

## toolkit-drift.py

Read-only проверка дрейфа управляемого контента: сравнение установленных артефактов с
реестром `{{NEUTRAL_ROOT}}/manifest.json`, который записал `bootstrap.sh`.

```bash
python3 {{NEUTRAL_ROOT}}/tools/toolkit-drift.py --repo .                 # advisory-отчёт
python3 {{NEUTRAL_ROOT}}/tools/toolkit-drift.py --repo . --strict        # код 1 при дрейфе
python3 {{NEUTRAL_ROOT}}/tools/toolkit-drift.py --repo . --json
python3 {{NEUTRAL_ROOT}}/tools/toolkit-drift.py --repo . --manifest {{NEUTRAL_ROOT}}/manifest.json
```

Манифест хранит SHA-256 **на момент установки**, поэтому проверка не зависит от повторного
рендера шаблонов: смена `DOC_ROOT`/окружения не даёт ложного дрейфа (в отличие от сравнения
с заново отрендеренными шаблонами). Проверяются два вида артефактов:

- `copy` — файл целиком управляется kit (правила, плейбуки, пакет спецификации, контракты,
  контекст, метрики, `hosts`, `tools`, skill): `missing`, если файла нет, `drift` при
  расхождении хэша;
- `managed-block` — сегмент между маркерами `ai-sdlc-toolkit:start`/`end` корневого файла
  инструкций (`AGENTS.md` | `CLAUDE.md` | `GEMINI.md`): `missing-block`, если маркеров нет,
  `drift` при расхождении. Правки пользователя **вне** блока дрейфом не считаются.

Дополнительно (advisory) сообщаются файлы в управляемых каталогах, которых нет в
манифесте (`untracked`); они не влияют на код возврата. Манифест сам в свой список не
входит. Если в репозитории несколько манифестов (несколько хостов), авто-обнаружение
неоднозначно — укажи нужный через `--manifest`.

Коды возврата: `0` — отчёт (в том числе при дрейфе), `1` — только при `--strict` и
обнаруженном дрейфе/пропаже, `2` — ошибка аргументов/окружения (например, манифест не
найден). Сравнение нормализует переводы строк (CRLF → LF), поэтому хэш не зависит от
платформы.

## debt-ratchet.py

Ratchet структурного долга: счётчик долга против хранимого бюджета (`--strict` — гейт CI).

```bash
python3 {{NEUTRAL_ROOT}}/tools/debt-ratchet.py --repo .                    # advisory-отчёт
python3 {{NEUTRAL_ROOT}}/tools/debt-ratchet.py --repo . --strict           # код 1 при росте
python3 {{NEUTRAL_ROOT}}/tools/debt-ratchet.py --repo . --json
python3 {{NEUTRAL_ROOT}}/tools/debt-ratchet.py --repo . --max-lines 500
python3 {{NEUTRAL_ROOT}}/tools/debt-ratchet.py --repo . --write-budget     # защёлкнуть (вниз)
```

Единый «долг» — сумма двух агрегатов: `oversized-file` (число исходников длиннее порога
строк) и `debt-marker` (число меток `TODO`/`FIXME`/`HACK`/`XXX`). Считаются только исходники
(`SOURCE_SUFFIXES`); документы и конфиги в долг не входят. Пропускаются каталоги с ведущей
точкой и `node_modules`/`dist`/`build`/`coverage`/`vendor`/`target`/`venv`; симлинки не
разворачиваются; нечитаемый артефакт помечается как `inconclusive`, скан продолжается.

Бюджет хранится в `{{NEUTRAL_ROOT}}/debt-budget.json` (это состояние репозитория, а не
управляемый kit-артефакт, поэтому он вне `manifest.json`). Инструмент **read-only по
умолчанию**. Флаг `--write-budget` атомарно пишет бюджет и берёт по каждому правилу
`min(сохранённое, текущее)`, поэтому уровень может **только снижаться** — поднять его выше
уже принятого нельзя по конструкции; запись отказывается, если цель — симлинк/hardlink.

Коды возврата: `0` — отчёт (в том числе рост без `--strict` и отсутствующий бюджет; тогда
гейт неактивен), `1` — только при `--strict` и росте долга сверх бюджета, `2` — ошибка
аргументов/окружения. Порог `max_lines` хранится в бюджете; расхождение с текущим
`--max-lines` помечается (`threshold_mismatch`), так как сравнение по разному порогу
некорректно.

## docs-lint.py

Read-only линт канонической документации: ссылки и токены шаблона.

```bash
python3 {{NEUTRAL_ROOT}}/tools/docs-lint.py --repo .                     # advisory-отчёт
python3 {{NEUTRAL_ROOT}}/tools/docs-lint.py --repo . --strict            # код 1 при находках
python3 {{NEUTRAL_ROOT}}/tools/docs-lint.py --repo . --json
python3 {{NEUTRAL_ROOT}}/tools/docs-lint.py --repo . --path .archcore --path docs/spec
```

По умолчанию линтуются Markdown-файлы нейтрального корня (`{{NEUTRAL_ROOT}}`); явные
`--path` (внутри репозитория) задают другой набор корней. Пропускаются каталоги с ведущей
точкой и `node_modules`/`dist`/`build`/`coverage`/`vendor`/`target`/`venv`; симлинки не
разворачиваются.

Проверяются два класса дефектов:

- `broken-link` — локальная ссылка, которая не разрешается в существующий файл или каталог
  внутри репозитория. Разбираются инлайновые ссылки `[…](target)` (цель может быть в `<…>` и
  содержать пробелы) и определения reference-style `[метка]: target`. Внешние URL,
  `mailto:`/`tel:`/`data:` и чистые якоря `#…` пропускаются; `#`-фрагмент и query срезаются;
  inline-code span (текст в обратных кавычках) и блоки кода не сканируются на ссылки.
  Ограждение блока кода закрывается только тем же символом (`` ` `` или `~`) и длиной не
  меньше открывающей;
- `token-*` — токен шаблона `{{ИМЯ}}`. `unrendered-token` — известное имя токена осталось
  не отрендеренным (установленный контент должен быть отрендерён); `unknown-token` — имени
  нет в контракте токенов `bootstrap.sh`; `malformed-token` — одиночный `{{` без закрытия.
  Inline-code span исключается и здесь; токены внутри fence-блоков проверяются.

Отчёт **advisory**: код `0` всегда, `1` — только при `--strict` и находках (для гейта CI),
`2` — ошибка аргументов/окружения. Нечитаемый артефакт помечается как `inconclusive`,
линт продолжается.

## review-risk.py

Read-only классификация риска набора изменений — помогает выбрать маршрут ревью перед merge.

```bash
python3 {{NEUTRAL_ROOT}}/tools/review-risk.py --repo .                     # advisory-отчёт
python3 {{NEUTRAL_ROOT}}/tools/review-risk.py --repo . --strict            # код 1 при пороге
python3 {{NEUTRAL_ROOT}}/tools/review-risk.py --repo . --json
python3 {{NEUTRAL_ROOT}}/tools/review-risk.py --repo . --base origin/main --fail-on high
python3 {{NEUTRAL_ROOT}}/tools/review-risk.py --repo . --path src/api/router.py
```

Изменённые файлы раскладываются по уровням `low`/`medium`/`high`/`critical` таксономии
«последствия · охват · восстановление · неопределённость · полномочия». Уровень файла —
**максимум** по сработавшим сигналам, уровень изменения — максимум по файлам; **размер диффа
риск не определяет** (широкая правка документации остаётся `low`).

Сигналы — фиксированные списки (`PATH_RULES`, `CONTENT_RULES`) в самом инструменте. По пути:
миграции/DDL и материалы секретов — `critical`; аутентификация/права, публичный API,
инфраструктура/CI, governance-контур — `high`; зависимости, конфиги, конкурентность —
`medium`; тесты, документация, ассеты — `low`. По **добавленным строкам** диффа: зашитый
секрет и разрушающий SQL — `critical`, подавление проверки (`# noqa`, `eslint-disable`,
`@ts-ignore`, `pytest.mark.skip`…) — `medium`. Файл без сигналов классифицируется
консервативно как `medium` (распознанный исходник или неизвестный тип) — отсутствие сигнала
не означает `low`.

Набор изменений берётся из git: `git diff --name-status -M <BASE>` (`BASE` по умолчанию
`HEAD` — незакоммиченные и уже закоммиченные поверх BASE правки). При переименовании/копии
берётся новый путь; у удалённого файла контент-правила неприменимы. Альтернативно `--path`
(можно несколько) читает файл целиком и отменяет git. Правки без добавленных строк
(например, бинарные) помечаются `inconclusive`.

Отчёт **advisory**: код `0` всегда (в том числе при риске без `--strict`), `1` — только при
`--strict` и достижении порога `--fail-on` (по умолчанию `high`), `2` — ошибка
аргументов/окружения (нет git, неизвестный ref, путь вне репозитория/отсутствует).

## skill-index.py

Read-only индекс скиллов репозитория с advisory-рекомендациями (инвентарь).

```bash
python3 {{NEUTRAL_ROOT}}/tools/skill-index.py --repo .                    # advisory-отчёт
python3 {{NEUTRAL_ROOT}}/tools/skill-index.py --repo . --strict           # код 1 при не-KEEP
python3 {{NEUTRAL_ROOT}}/tools/skill-index.py --repo . --json
python3 {{NEUTRAL_ROOT}}/tools/skill-index.py --repo . --path .trae/skills
```

Скилл — это каталог с файлом `SKILL.md`; индекс выводится из файловой системы. По каждому
скиллу собираются факты (имя/описание из frontmatter, версия, лицензия, признак внешнего
провенанса по ключам `source`/`origin`/`upstream`, размер, число файлов, хэш) и применяется
фиксированный список правил `RULES`: `missing-frontmatter`, `missing-description`,
`oversized`, `unlicensed-external` → `REVIEW`; `duplicate-name`, `duplicate-content` →
`MERGE_CANDIDATE`; `stub` → `REMOVE_CANDIDATE`. Уровень скилла — **максимум** по сработавшим
правилам; дубликаты помечают всех участников. Рекомендация — предложение, а не действие:
инструмент ничего не переименовывает и не удаляет.

Пропускаются служебные и сборочные каталоги (`.git`, `.sdlc-backup-A`, `node_modules`/
`dist`/`build`/`coverage`/`vendor`/`target`/`venv`); каталоги скиллов хоста (скрытые,
вида `.trae/skills`) обходятся. Симлинки не разворачиваются: и симлинк-`SKILL.md`, и
симлинк-каталог помечаются `inconclusive`. Авто-корень — весь репозиторий; явные `--path`
должны существовать и быть каталогами внутри репозитория.

Коды возврата: `0` — отчёт (в том числе при рекомендациях без `--strict` и когда скиллов
нет), `1` — только при `--strict` и наличии хотя бы одной не-`KEEP` рекомендации, `2` —
ошибка аргументов/окружения.

## context-pack.py

Read-only **single-call** сборка контекста под scope (по образцу ADR-012).

```bash
python3 {{NEUTRAL_ROOT}}/tools/context-pack.py --repo . --scope standard \
    --knowledge .archcore/SPEC-12/SPEC.md --execution src/api/router.py \
    --verification tests/test_router.py
python3 {{NEUTRAL_ROOT}}/tools/context-pack.py --repo . --scope debug \
    --knowledge spec/DEBUG.md --execution logs/repro.txt \
    --verification tests/test_regression.py --graph --json
```

Источники задаются **явно** и раскладываются по плоскостям `knowledge` → `execution` →
`verification` (фиксированный порядок; внутри плоскости — по пути). Плоскости scope
(`trivial`/`small`/`standard`/`complex`/`debug`/`vague`/`onboard`) заданы таблицей
`context/compilation.md`: плоскость вне scope отклоняется (`PLANE_NOT_IN_SCOPE`), а
отсутствие обязательной плоскости — `CONTEXT_INCOMPLETE`. Единый блок обрамлён маркерами
`<!-- ai-sdlc-context:begin/end -->`, каждый источник — маркерами `source`/`source-end`; в
конце печатается строка фиксации `context: scope=…, sources=[…], graph=on|off`
(`--graph` помечает собранную карту кода Graphify — `graph=on`, см. `compilation.md`).

Контекст попадает в промпт агента, поэтому действуют политики безопасности (как у
остальных инструментов kit): путь-материал секретов (`.env`, `id_rsa`, `credentials`,
`*.pem`/`*.key` — паттерн `secret-material` из `review-risk.py`) отклоняется
(`SECRET_SOURCE`); симлинк-источник (или симлинк-компонент пути) не разворачивается
(`SOURCE_SYMLINK`); содержимое с собственными маркерами контекста kit (подстрока
`ai-sdlc-context:`) отклоняется — иначе границы блока неоднозначны (`SOURCE_HAS_MARKERS`).

Лимит собранного текста — `--limit` (по умолчанию `262144` байта); превышение — отказ
`CONTEXT_TOO_LARGE`, текст **никогда** не усекается. Инструмент ничего не пишет: stdout —
единый блок (в JSON-режиме — конверт со схемой `ai-sdlc.context-pack.v1`).

Коды возврата (по образцу ADR-012, отличие от остальных инструментов kit): `0` — собрано;
`1` — `INTERNAL_ERROR`; `2` — отказ аргументов/окружения (`INVALID_ARGUMENT`,
`UNKNOWN_SCOPE`, `PLANE_NOT_IN_SCOPE`, `DUPLICATE_SOURCE`, `PATH_ESCAPE`, `SECRET_SOURCE`,
`CONTEXT_TOO_LARGE`, `ROOT_NOT_FOUND`); `3` — источник/путь не разрешён
(`SOURCE_NOT_RESOLVED`, `SOURCE_UNREADABLE`, `SOURCE_SYMLINK`, `SOURCE_HAS_MARKERS`); `4` —
недопустимое состояние scope (`CONTEXT_INCOMPLETE`). На любом ненулевом коде stdout пуст.

## Из кита

Из корня кита:

```bash
make audit REPO=/abs/path/to/repo
make drift REPO=/abs/path/to/repo
make debt REPO=/abs/path/to/repo
make docs-lint REPO=/abs/path/to/repo
make risk REPO=/abs/path/to/repo
make skills REPO=/abs/path/to/repo
make context REPO=/abs/path/to/repo SCOPE=standard ARGS="--execution src/x.py"
```

