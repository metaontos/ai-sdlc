[English](README.md) | **Русский**

# Модуль 04 — Гейты, безопасность и наблюдаемость

Этот модуль — про «тормоза» процесса AI-SDLC: точки, где агент обязан остановиться,
security-контур, формальные контракты ролей, компиляцию контекста, observation loop и метрики.
Здесь почти нет кода — почти всё про дисциплину доказательств.

## Цели обучения

После модуля вы:

- называете все девять gate-точек, их условие прохода и обязательное доказательство;
- различаете `egm-review` (пре-код) и review-skill хост-агента (пост-код) и формат отчёта `BLOCK`/`FIX`/`NIT`;
- применяете security/privacy/licensing gate к своему диффу и фиксируете результат в `security:`-секции evidence bundle;
- читаете контракты ролей и собираете контекст под scope задачи;
- замыкаете observation loop: распознаёте три вида дрейфа и оформляете его пакетом;
- снимаете метрики SDD read-only инструментом.

## Предпосылки

- Пройдены предыдущие модули, прежде всего [Модуль 03 — Пакет спецификации и трассируемость](../03-spec-trace/README.ru.md):
  контур применён к репозиторию, `.archcore/` существует, пакет спецификации ведётся.
- Понятен жизненный цикл SDD: `intake → discovery → spec → design → plan → implementation → convergence → verification → delivery`.
- Песочница `$SANDBOX` = `/tmp/ai-sdlc-sandbox` — git-репозиторий с уже применённым контуром (`.trae/`).
- Kit = `<PATH_TO_AI_SDLC>`.
- В `PATH`: `archcore`, `python3`, `git`.

## Урок 1. Девять гейтов

**Гейт** — точка, где агент обязан остановиться и не продолжать без выполнения условия.
Источник — [sdlc-gates.md](../../../template/rules/sdlc-gates.md) и §4 [METHODOLOGY.md](../../../METHODOLOGY.ru.md).

| # | Gate | Когда | Условие прохода | Обязательное доказательство |
|---|---|---|---|---|
| 1 | design gate | до утверждения спецификации (`standard`/`complex`) | Goldfish-ревью (`egm-review`) проведено, отчёт в `.archcore/`, `BLOCK` закрыты | отчёт ревью + evidence bundle |
| 2 | spec approval gate | утверждение спецификации | статус пакета `review → approved` | `lifecycle:` в секции `# Meta` + evidence bundle |
| 3 | plan gate | после построения плана (изменение >1 файла) | план в `.archcore/` утверждён пользователем | план + evidence bundle |
| 4 | convergence gate | перед review | каждая клауза реализована или отложена с причиной; orphan-связей нет; расхождения `code-wrong`/`spec-wrong` закрыты | запись в evidence bundle |
| 5 | review gate | после реализации, перед merge/PR | review (review-skill хост-агента) пройден, findings закрыты | отчёт review + evidence bundle |
| 6 | security/privacy/licensing gate | перед merge | секреты/PII/лицензии проверены | `security:`-секция evidence bundle |
| 7 | approval gate | перед `commit`/`push`/`merge`/PR/deploy | явное разрешение пользователя | разрешение (явный ответ) |
| 8 | CI gate | на PR | обязательные проверки зелёные, branch protection активна | ссылка на CI run |
| 9 | observation gate | после выката | сигналы, объявленные в спеке, проверены; дрейф оформлен | запись в evidence bundle / новый пакет |

Разграничение ревью: `egm-review` — **пре-код** (design gate, по спеке, роем персон);
review-skill хост-агента — **пост-код** (review gate, по диффу перед merge).

Формат отчёта ревью:

```text
BLOCK: <must fix>     нельзя мержить
FIX:   <should fix>   исправить до мержа или явно отложить с причиной
NIT:   <optional>     мелочь
```

**Evidence bundle** обязателен на design/implement/review/security/release; формат —
[evidence-bundle.md](../../../template/spec-package/evidence-bundle.md), хранение — `.archcore/`
(`process/evidence`) через MCP. Доказательство принимается, только если оно воспроизводимо и
получено **не тем же действием**, что проверяется («проверка проверяющего»). Отсутствие
обязательного доказательства = гейт не пройден.

## Урок 2. Security/privacy/licensing gate

Гейт перед merge; для `trivial`/`small` — сокращённый режим (только секреты).
Источник — [security-checklist.md](../../../template/spec-package/security-checklist.md).

**Секреты.** Никогда не читать `.env` и файлы с секретами; не передавать их в промпты/логи.
MCP-конфиг и код содержат только ссылки на переменные окружения, а не значения. Найденный в
диффе секрет — `BLOCK`. Пример проверки (сверить со стеком):

```bash
git diff --cached | rg -i 'api[_-]?key|secret|token|password' || true
```

**PII.** Категории персональных данных, основание обработки и срок хранения объявляются в
спеке; PII не пишется в логи, метрики и сообщения об ошибках; внешние вызовы (LLM/третьи
стороны) не получают PII без явного решения. Незакрытая PII-проблема — `BLOCK`.

**Лицензии и supply chain.** Новые зависимости проверяются на совместимость лицензий и
происхождение; версии зафиксированы (lock-файл), версии не «плавают»; SBOM/скан уязвимостей
пройден, если применимо.

**Authority boundaries.** Write-инструменты (production, БД, deploy, платежи, права) — только
с явного разрешения. Агент не расширяет сам свои полномочия (не правит правила/CI в обход
гейта). Необратимые операции имеют подтверждение и план отката.

**Результат гейта** — запись в evidence bundle, секция `security:` (`secrets`/`licenses`/`privacy`).

## Урок 3. Контракты ролей и компиляция контекста

**Контракт роли** — формальное описание роли/субагента. Форма (см.
[contracts/README.md](../../../template/contracts/README.md)):

```text
role:        <имя роли>
input:       что на входе и в каком виде
output:      что на выходе и в каком формате
reads:       доступ на чтение
writes:      куда разрешена запись и через какой инструмент
may:         разрешённые действия
must-not:    запреты
failure:     поведение при невыполнимых предусловиях
```

Роли: `orchestrator` (Elephant), `designer`, `implementer`, `reviewer`, `egm-persona`
(read-only субагент).

Полномочия разнесены по плоскостям:

| Плоскость | Кто | Может писать |
|---|---|---|
| Knowledge | Archcore MCP (единственный писатель — оркестратор) | `.archcore/` через MCP |
| Orchestration | Orchestrator | статусы, гейты, маршрутизация |
| Execution | Implementer | код, тесты, worktrees |
| Verification | Reviewer / субагенты-персоны | отчёты; персоны — только возвращают findings |
| Delivery | человек + CI | merge, deploy, branch protection |

**Инвариант:** писатель в Knowledge plane (он же Orchestrator) **не является** единственным
автором проверки; verification-роли read-only и получают нулевой контекст.

**Компиляция контекста** — явная сборка рабочего контекста роли по scope
([compilation.md](../../../template/context/compilation.md)):

| scope | Knowledge | Execution | Verification |
|---|---|---|---|
| `trivial` | — | изменяемый файл | playbook lint/build |
| `small` | ближайший контекст файла | файл + тесты | playbook test |
| `standard` | SPEC + релевантные ADR + locus | затронутые модули + playbooks | playbook test/lint/typecheck |
| `complex` | весь пакет спеки + граф трассируемости + карта кода | затронутые модули + worktrees | playbooks + независимый review |
| `debug` | спека/контракт + логи/воспроизведение | воспроизведение + диагноз | тест-регрессия |
| `onboard` | существующая документация (locus), README | точки входа | — |

Контекст фиксируется одной строкой в отчёте:

```text
context: scope=<x>, sources=[.archcore/SPEC-12, ADR-3, docs/spec/...], graph=on|off
```

**Антипаттерны:** «прочитаю весь репозиторий»; загрузка `.archcore/` без конкретного пакета;
смешивание locus-документации и дублей из `.archcore/` в одном контексте.

## Урок 4. Observation loop и метрики

Жизненный цикл не заканчивается merge: наблюдение замыкается обратно в спеку
([observation-loop.md](../../../template/spec-package/observation-loop.md)).

```text
spec (verified) → release → observe → feedback → drift? → spec update → re-verify
```

Три вида дрейфа:

- **spec-drift** — код/поведение ушло от спецификации;
- **observation-drift** — реальность не подтверждает допущения/outcomes спеки;
- **temporal-drift** — спецификация устарела по времени (зависимости, окружение).

Дрейф оформляется **новым пакетом** (или правкой текущего через MCP `update_document`
с обоснованием), а не «тихой» правкой кода. Пакет проходит обычный цикл; старый пакет
помечается `superseded` со связью `supersedes`. Непроверенные наблюдения — `OPEN ITEMS` в
evidence bundle; `OPEN ITEMS` без причины — `BLOCK`.

**Метрики SDD** ([sdd-metrics.md](../../../template/metrics/sdd-metrics.md)) — индикаторы
состояния спецификации, а **не** KPI людей:

| Метрика | Формула | Источник | Ориентир |
|---|---|---|---|
| Trace completeness | требования с ≥1 `implements` и ≥1 `verifies` ÷ всего требований | граф Archcore / `TRACE` | ≥ 0.9 |
| Orphan count | orphan-требований + orphan-реализаций + orphan-документов | файловый аудит + review кода | 0 (или объяснены) |
| Gate pass rate | гейты, пройденные с первого раза ÷ всего гейтов | отчёты гейтов (evidence) | рост |
| Spec churn | изменения документов после `approved` ÷ всего изменений пакета | `git log` по doc-paths | умеренный |
| Rework rate | пакеты, вернувшиеся `implemented → draft/review` ÷ всего пакетов | журнал статусов | низкий |
| Lead time | от `approved` до `verified` | timestamps документов/гейтов | стабильный |

Инструмент считает документы по статусам, TRACE-связи, trace completeness,
orphan-требования/документы и число коммитов документации (`documentation_commits`).
Последнее не является Spec churn: для него нужна история пакета после `approved`.
Orphan-реализации проверяются review кода; `gate pass rate`/`rework rate`/`lead time`
требуют журнала гейтов и сводятся вручную.
Падение trace completeness или рост orphan — сигнал к стадии convergence.

## Ключевые артефакты и ссылки

| Артефакт | Путь в kit | Назначение |
|---|---|---|
| Правила гейтов | [template/rules/sdlc-gates.md](../../../template/rules/sdlc-gates.md) | девять gate-сценариев, формат отчёта ревью |
| Security-чеклист | [template/spec-package/security-checklist.md](../../../template/spec-package/security-checklist.md) | секреты, PII, лицензии, authority boundaries |
| Observation loop | [template/spec-package/observation-loop.md](../../../template/spec-package/observation-loop.md) | delivery → observe → drift |
| Evidence bundle | [template/spec-package/evidence-bundle.md](../../../template/spec-package/evidence-bundle.md) | единый артефакт доказательств на гейт |
| Контракты ролей | [template/contracts/README.md](../../../template/contracts/README.md) | формы ролей и плоскости |
| Компиляция контекста | [template/context/compilation.md](../../../template/context/compilation.md) | сборка контекста по scope |
| Метрики SDD | [template/metrics/sdd-metrics.md](../../../template/metrics/sdd-metrics.md) | определения и ориентиры |
| Инструмент аудита | [template/tools/sdd_audit.py](../../../template/tools/sdd_audit.py) | read-only трассируемость и метрики |
| Методичка / ядро | [METHODOLOGY.md](../../../METHODOLOGY.ru.md), [README.md](../../../README.ru.md) | §4, §14–§19 |
| Следующий модуль | [../05-contribute/README.md](../05-contribute/README.ru.md) | развитие kit |

## Типичные ошибки

- Мержить, не пройдя convergence gate: «код и спека разойдутся молча».
- Считать, что «всё работает» = гейт пройден, без обязательного evidence bundle.
- Признавать доказательство, полученное тем же действием, что проверяется (автор проверяет себя).
- Разрешать спор кода и спеки молча вместо `code-wrong`/`spec-wrong` с обоснованием.
- Оформлять дрейф «тихой» правкой кода вместо нового пакета и связи `supersedes`.
- Трактовать метрики как KPI людей, а не как индикаторы состояния спеки.
- Собирать контекст «на всякий случай» (весь репозиторий вместо пакета под scope).
