[English](README.md) | **Русский**

# Модуль 02 — Рабочий цикл (жизненный цикл SDD + гейты)

Модуль описывает обязательный цикл работы агента над изменением в репозитории с
применённым контуром: `intake → discovery → spec → design → plan → implementation →
convergence → verification → delivery` и девять gate-точек, на которых агент обязан
остановиться.

Теория процесса — [METHODOLOGY.md](../../../METHODOLOGY.ru.md) (§3–§4, §10, §14–§15).
Правила, которые читает агент в целевом репозитории — sdlc-core и sdlc-gates.

## Цели обучения

После модуля вы умеете:

- объявлять `scope` и `context` одной строкой и классифицировать задачу по таблице triage;
- объяснять, зачем нужен design gate (Goldfish-ревью) и как устроен рой read-only персон;
- различать design gate и review gate (`egm-review` против review-skill хост-агента);
- понимать, почему код не меняется до утверждения плана;
- проводить convergence и понимать, чем он отличается от review;
- собирать evidence bundle как обязательное доказательство на гейт.

## Предпосылки

- Пройден Модуль 01 (установка контура; в песочнице есть `.trae/`).
- Есть песочница — git-репозиторий, где применён контур (`$SANDBOX=/tmp/ai-sdlc-sandbox`).
- Доступен triage-skill хост-агента и, для design gate, инструмент изолированных субагентов.
- Ориентируетесь в [канoническом пакете спецификации](../../../template/spec-package/README.md).

## Урок 1. Triage и scope

Перед любой задачей, меняющей код, агент загружает triage-skill хост-агента (имя задаёт
адаптер) и объявляет строку классификации:

```text
triage: scope=<trivial|small|standard|complex|debug|vague|onboard>, loading=<skills>
```

Если изменение затрагивает несколько модулей или репозиториев, добавляется
`topology=multi-module`. Таблица `scope` определяет, какие skills подключаются
(все — из файла [sdlc-core.md](../../../template/rules/sdlc-core.md); ниже — соответствие):

| scope | Сигнал | Что подключается |
|---|---|---|
| `vague` | пространство задачи не определено | `design` |
| `trivial` | опечатка, переименование, только docs, ≤1 строки, чистый вопрос | — |
| `small` | одна функция, один файл, ≤50 LOC, или только тесты | `tdd` |
| `standard` | фича или изменение исходного кода | `design`, `plan`, `tdd`, `review` |
| `complex` | новая система, ≥5 задач, параллельные правки | `design`, `plan`, `worktree`, `subagents`, `review`, `ship` |
| `debug` | сломано, регрессия, падающий тест | `debug` |
| `onboard` | существующий проект без тех-спеки | `onboard` |

Правило: **если подходят несколько scope — выбирай меньший**. «feature change» —
это изменение публичного контракта; «source code» — код/схема/конфиг, меняющие
поведение; docs, тесты, примеры, CI и тулинг в это не входят.

Второй обязательной строкой фиксируется собранный контекст под scope
(правила — [context/compilation.md](../../../template/context/compilation.md)):

```text
context: scope=<x>, sources=[.archcore/SPEC-12, ADR-3, docs/spec/...], graph=on|off
```

Контекст выбирается **под scope**, а не «на всякий случай»; лишний контекст размывает
требования, недостающий порождает догадки. `.env` и секреты в контекст не попадают никогда.

## Урок 2. Design и Goldfish design gate

Для `standard`/`complex` первый этап — design: спецификация собирается как пакет через
Archcore MCP в `.archcore/`. До её утверждения проходит **обязательный design gate** —
skill `egm-review` (Goldfish-ревью).

- Рой **read-only** субагентов-персон запускается **параллельно**: `egm-zoom-out`,
  `egm-comprehension`, `egm-critic`, `egm-readiness`
  (`template/agents/egm-*.md` в целевом репозитории — `{{NEUTRAL_ROOT}}/agents/`).
- Каждый субагент видит **ровно два артефакта**: абсолютный путь к файлу спеки и файл
  персоны. Ни истории диалога, ни кода, ни других персон — **нулевой контекст**.
- Субагенты читают raw-файл спеки read-only; findings возвращаются вызывающему агенту.
- Формат finding: `[BLOCK|FIX|NIT] <раздел спеки> — <суть> — <почему>`.
  `BLOCK` закрываются до утверждения спеки; `FIX`/`NIT` — закрываются или явно откладываются.
- Отчёт пишет **только** оркестратор (Elephant) в `.archcore/` через MCP
  (`create_document`, `type: research`, `directory: process/reviews`). Прямой file-write
  в `.archcore/**` запрещён.
- **Fail-first:** если инструмент запуска субагентов недоступен (или нет спеки/персон) —
  работа **останавливается**, ревью не подменяется рассуждением в общем контексте.

Контракт персоны: персоны не смешивают фокусы, код не читают, в `.archcore/` не пишут
(см. [contracts/README.md](../../../template/contracts/README.md), роль `egm-persona`).

## Урок 3. Plan gate и утверждение

После закрытия `BLOCK` спека утверждается пользователем (spec approval gate, статус
`review → approved`), затем строится план — `PLAN.md` в `.archcore/` через Archcore MCP.

Plan gate: **до изменения более одного файла должен существовать план**, утверждённый
пользователем. Ключевое правило цикла: **код не меняется до утверждения плана**.

Разница объёма:

- `standard` — `design → design gate → утверждение спеки → plan → утверждение плана →
  tdd/debug → convergence → review → ship`;
- `complex` — то же плюс `worktree` и `subagents`; при нескольких параллельных правках
  добавляется `ship`; план крупнее (декомпозиция на ≥5 задач).

Для `trivial`/`small` design и plan пропускаются — сразу к `tdd`.

## Урок 4. Реализация и Convergence

Реализация идёт по утверждённому плану в цикле `tdd`/`debug`. Между реализацией и
review/merge стоит **обязательный явный шаг — convergence** (стадия 7 жизненного цикла
пакета, см. [spec-package/README.md](../../../template/spec-package/README.md)).

Проверки convergence:

- каждая клауза `SPEC.md` либо реализована, либо явно отложена с причиной;
- нет «кода вне спеки» — каждая существенная ветка кода соответствует клаузе;
- связи `TRACE` восстановлены (нет orphan-требований и orphan-реализаций);
- расхождения разрешены по правилу `code-wrong` (правим код) или `spec-wrong`
  (правим спеку через MCP, с обоснованием);
- статусы документов пакета подняты до `implemented`.

Результат convergence — **запись в evidence bundle**: список расхождений и как каждое
закрыто. Молчаливое расхождение кода и спеки не допускается. Convergence не заменяет
review: он сводит код и спеку, а review независимо проверяет реализацию.

## Урок 5. Review, evidence и ship

Review gate — review-skill хост-агента (**post-code**), запускается ревьюером **против ветки**
(диффа), а не против намерения. Проверки: (1) код и качество — spec match, lint/format/
typecheck, tests, edges, security, scope; (2) соответствие каноническим документам —
сравнение ветки против `.archcore/` в обе стороны: `code-wrong` / `spec-wrong`;
(3) структурная проверка (Graphify или явный fallback grep с оговоркой в отчёте).

Формат отчёта: `BLOCK` (нельзя мержить) / `FIX` (исправить до мержа) / `NIT` (мелочь).
`BLOCK` закрываются до merge; `FIX` — закрываются или явно откладываются с причиной.
Ревьюер не правит код в рамках ревью и не одобряет без evidence bundle.

**Evidence bundle** обязателен на design/implement/review/security/release. Это единый
артефакт доказательств на гейт (тесты, линт, сборка, CI-run, ручные проверки, трассируемость,
безопасность), хранится в `.archcore/` (`process/evidence`) через MCP, формат —
[evidence-bundle.md](../../../template/spec-package/evidence-bundle.md). Доказательство
принимается, только если оно воспроизводимо и получено **не тем же действием**, что
проверяется («проверка проверяющего»); отсутствие обязательного доказательства = гейт
не пройден.

Далее — ship, но **approval gate** не обходится: `commit`/`push`/`merge`/PR/deploy
выполняются **только с явного разрешения пользователя** (см. [sdlc-gates.md](../../../template/rules/sdlc-gates.md)).

## Ключевые артефакты и ссылки

| Артефакт / тема | Файл в kit |
|---|---|
| Обязательный workflow и triage | [template/rules/sdlc-core.md](../../../template/rules/sdlc-core.md) |
| Gate-сценарии (design…observation) | [template/rules/sdlc-gates.md](../../../template/rules/sdlc-gates.md) |
| Цикл и Goldfish-ревью | [METHODOLOGY.md](../../../METHODOLOGY.ru.md) §3–§4, §10 |
| Skill Goldfish-ревью (design gate) | [template/skill/egm-review/SKILL.md](../../../template/skill/egm-review/SKILL.md) |
| Компиляция контекста | [template/context/compilation.md](../../../template/context/compilation.md) |
| Пакет спецификации и convergence | [template/spec-package/README.md](../../../template/spec-package/README.md) |
| Evidence bundle | [template/spec-package/evidence-bundle.md](../../../template/spec-package/evidence-bundle.md) |
| Контракты ролей | [template/contracts/README.md](../../../template/contracts/README.md) |
| Следующий модуль | [../03-spec-trace/README.md](../03-spec-trace/README.ru.md) |

## Типичные ошибки

- **Пропустить triage** и начать менять код без строки `triage:` и `context:`.
- **Выбрать больший scope** там, где подходит меньший (правило — меньший).
- **Подменить Goldfish-ревью рассуждением** в общем контексте, когда нет инструмента
  субагентов (правильно — остановиться).
- **Менять код до утверждения плана** или писать спеку под код молча.
- **Смешать design gate и review gate**: `egm-review` — пре-код, ревью спеки;
  review-skill хост-агента — пост-код, ревью реализации перед merge.
- **Пропустить convergence** и уйти в review с расхождением код↔спека.
- **Считать «всё работает» доказательством**: без evidence bundle гейт не пройден.
- **Сделать commit/push/merge/PR/deploy** без явного разрешения пользователя.
