[English](README.md) | **Русский**

# Модуль 03 — Пакет спецификации и трассируемость

Модуль описывает, как изменение оформляется не одним файлом, а **версионируемым пакетом**
взаимосвязанных артефактов с единым жизненным циклом, и как отслеживать связи между
требованиями, решениями, кодом и тестами (трассируемость).

Теория — [METHODOLOGY.md](../../../METHODOLOGY.ru.md) (§14–§15, §19). Канон — каталог
[template/spec-package](../../../template/spec-package/README.md).

## Цели обучения

После модуля вы умеете:

- перечислять состав канонического пакета спецификации и типы документов в Archcore;
- разбирать структуру `SPEC.md` по шаблону `SPEC.tmpl.md`, писать нормативные клаузы;
- объяснять шкалу статусов пакета и кодирование статуса в инструменте;
- строить типизированные связи `TRACE` и читать матрицу трассируемости;
- находить orphan-требования/реализации/документы и оценивать blast radius;
- запускать read-only аудит `sdd_audit.py` и интерпретировать отчёт.

## Предпосылки

- Пройден Модуль 02 (методичка цикла и гейтов).
- Есть песочница `$SANDBOX=/tmp/ai-sdlc-sandbox` с применённым контуром и `.archcore/`.
- Доступен `python3` (stdlib) и Archcore MCP для создания документов.

## Урок 1. Канонический пакет спецификации

Спецификация в SDD — **не один файл, а версионируемый пакет** взаимосвязанных нормативных
артефактов. Пакет — **единица управления**: у него один владелец, один жизненный цикл и один
набор доказательств на гейт.

| Артефакт | Назначение | Тип в Archcore | Каталог |
|---|---|---|---|
| `SPEC.md` | нормативные требования, сценарии, контракты, критерии приёмки | `spec` | `<locus>/specs/<id>/` или `.archcore/` |
| `PLAN.md` | декомпозиция на задачи с приёмкой | `plan` | `.archcore/` (`process/plans`) |
| `DESIGN.md` / ADR | архитектурные решения и их последствия | `adr` | `.archcore/` |
| `RESEARCH.md` | пре-код ревью (Goldfish) и исследования | `research` | `.archcore/` (`process/reviews`) |
| `EVIDENCE.md` | пакет доказательств на гейт | `evidence` | `.archcore/` (`process/evidence`) |
| `TRACE` | типизированные связи с требованиями/кодом/тестами | relations | граф Archcore |

Структура `SPEC.md` задаётся шаблоном [SPEC.tmpl.md](../../../template/spec-package/SPEC.tmpl.md).
Frontmatter (шапка): `title`, `status`. Archcore MCP сохраняет из шапки только эти поля,
поэтому `id`, `lifecycle`, `owner`, `created`, `locus` ведутся в секции `# Meta` тела документа.
Ключевые секции:

- **Problem** и **Intended outcomes** — проблема и наблюдаемый результат (без решения);
- **Functional requirements** — клаузы `R-001`, `R-002`, каждая **нормативна** (модальный
  глагол MUST/SHOULD/MAY), проверяема и имеет ID;
- **Quality attributes** — `Q-001` (производительность/надёжность/безопасность — измеримо);
- **Acceptance criteria** — `AC-001 ← R-001` (как проверяем);
- **Trace links** — типизированные связи (формат — [traceability.md](../../../template/spec-package/traceability.md)).

Типы документов в Archcore: `spec`, `plan`, `adr`, `research`; связи хранятся как `relations`.

## Урок 2. Жизненный цикл и статусы

Статус пакета и каждого документа идёт по единой шкале:

```text
draft → review → approved → implemented → verified → superseded
                     │            │            │
                     └────────────┴────────────┴──► rejected (из любого состояния)
```

Переходы и обязательные доказательства (из [spec-package/README.md](../../../template/spec-package/README.md)):

| Из | В | Условие входа | Обязательное доказательство |
|---|---|---|---|
| `draft` | `review` | пакет собран, есть `SPEC.md` и `TRACE` | — |
| `review` | `approved` | design gate пройден, `BLOCK` закрыты | отчёт Goldfish в `.archcore/` |
| `approved` | `implemented` | план утверждён, код написан, convergence пройдена | evidence bundle (тесты/линт/CI) |
| `implemented` | `verified` | review gate и независимая проверка пройдены | evidence bundle + review-отчёт |
| `verified` | `superseded` | вышла новая версия или требование отменено | ссылка `supersedes` на новый пакет |

**Кодирование статуса в инструменте.** Archcore оперирует грубой шкалой
(`draft`/`accepted`/`rejected`): до `approved` документ хранится как `draft`, начиная с
`approved` — как `accepted`. Точный шаг (`review`/`implemented`/`verified`/`superseded`)
фиксируется полем `lifecycle:` в секции `# Meta` тела документа и в `TRACE`. Так шкала не
зависит от возможностей конкретного хоста.

Девять стадий жизненного цикла (нумерация из spec-package):

1. **Intake** — приём запроса, triage.
2. **Discovery** — сбор фактов, границ, ограничений.
3. **Specification** — сборка пакета, `SPEC.md` + `TRACE`, `draft → review`.
4. **Architecture & design** — ADR/`DESIGN.md`, привязка к требованиям.
5. **Planning** — `PLAN.md`, `review → approved`.
6. **Implementation** — код по утверждённому плану.
7. **Convergence** — сведение кода и спецификации перед review/merge, `approved → implemented`.
8. **Verification** — review gate + независимые проверки, `implemented → verified`.
9. **Delivery & observation** — выкат, наблюдение, обратная связь в спеку.

## Урок 3. Трассируемость

Трассируемость — **типизированный граф**: каждое ребро имеет тип (семантику) и направление.
Словарь типов связей:

| Тип | Направление | Смысл |
|---|---|---|
| `satisfies` | требование → источник намерения | требование удовлетворяет цель/ограничение |
| `refines` | артефакт → артефакт | уточняет/детализирует |
| `implements` | код → требование | реализация удовлетворяет требованию |
| `verifies` | тест → требование | проверка подтверждает требование |
| `derives-from` | артефакт → артефакт | выведен из |
| `depends-on` | артефакт → артефакт | зависимость порядка/данных |
| `mitigates` | решение → риск | снимает риск |
| `supersedes` | новый → старый | заменяет версию |

Правила: ребро всегда **типизировано** (нетипизированная «ссылка» графом не считается);
направление фиксировано (`A <тип> B` — от источника к цели); одна пара «узел-тип-узел»
встречается один раз.

**Матрица трассируемости** — проекция графа «требование × артефакт» (столбцы
`implements`/`verifies`/`refines`, плюс статус); источник истины — граф.

**Orphan** — узел без обязательных связей:

- **orphan-требование** — требование без `implements` и/или без `verifies`;
- **orphan-реализация** — существенная ветка кода без `implements` (код вне спеки);
- **orphan-документ** — документ без входящих/исходящих связей.

**Blast radius (impact analysis):** перед изменением требования/контракта обойдите граф от
узла по рёбрам `implements`, `verifies`, `refines`, `derives-from` и соберите затронутые
артефакты — все они попадают в scope изменений.

## Урок 4. Аудит

Аудит трассируемости и метрик выполняет read-only инструмент
[tools/sdd_audit.py](../../../template/tools/README.md) (stdlib `python3`, ничего не меняет):

```bash
python3 template/tools/sdd_audit.py --repo <path> --trace          # orphan-детект и связи
python3 template/tools/sdd_audit.py --repo <path> --metrics        # статусы, lifecycle, коммиты docs
python3 template/tools/sdd_audit.py --repo <path> --trace --metrics --json
python3 template/tools/sdd_audit.py --repo <path> --docs-root .archcore --docs-root docs/spec
```

Корни документации по умолчанию: `.archcore`, `docs/spec`, `docs`
(берутся существующие). Из корня kit удобно вызывать:

```bash
make audit REPO=/abs/path/to/repo
```

Отчёт **носит рекомендательный характер**: он не блокирует merge сам по себе, но каждый
найденный orphan должен быть либо **закрыт**, либо **явно объяснён в evidence bundle**.
Требование считается покрытым, если оно стоит **целью** связи `implements`/`verifies`
(то есть справа: `module implements R-001`, `test verifies R-001`).
Связи должны быть отдельными строками в секции `Trace links` / `TRACE` либо документе
`TRACE.md`; учебные code blocks не учитываются. Область требования — документ:
`SPEC-001/R-001`. Для междокументных связей с неоднозначным коротким ID указывайте
полный ID. Без требований completeness = `null`, а не 100%.

## Ключевые артефакты и ссылки

| Артефакт / тема | Файл в kit |
|---|---|
| Состав пакета, статусы, convergence | [template/spec-package/README.md](../../../template/spec-package/README.md) |
| Шаблон спецификации | [template/spec-package/SPEC.tmpl.md](../../../template/spec-package/SPEC.tmpl.md) |
| Словарь связей, orphan, blast radius | [template/spec-package/traceability.md](../../../template/spec-package/traceability.md) |
| Evidence bundle | [template/spec-package/evidence-bundle.md](../../../template/spec-package/evidence-bundle.md) |
| Аудит и метрики | [template/tools/README.md](../../../template/tools/README.md) |
| Пакет и трассируемость в методологии | [METHODOLOGY.md](../../../METHODOLOGY.ru.md) §14–§15, §19 |
| Предыдущий модуль | [../02-workflow/README.md](../02-workflow/README.ru.md) |

## Типичные ошибки

- **Вести изменение одним файлом** вместо пакета — теряется владелец, lifecycle и evidence.
- **Писать клаузы без модальности** (MUST/SHOULD/MAY) — клауза не нормативна и не проверяема.
- **Путать `status` и `lifecycle`**: `status` — грубая шкала инструмента
  (`draft`/`accepted`/`rejected`), точный шаг хранится в поле `lifecycle:`.
- **Использовать нетипизированную «ссылку»** вместо связи с типом.
- **Игнорировать orphan**: отчёт рекомендательный, но orphan нужно закрыть или объяснить.
- **Менять требование без blast radius** — затронутые артефакты вне scope.
- **Править `.archcore/*.md` напрямую** вместо MCP (`create_document`/`add_relation`).
