**English** | [Русский](README.ru.md)

# Agent contracts

A contract describes **what** a role receives as input, **what** it produces, what **authority**
it has, and what **prohibitions** apply. Contracts make roles verifiable and prevent a single agent
from closing planning, implementation, and verification onto itself.

The contents of this directory are copied into the target repository (`{{NEUTRAL_ROOT}}/contracts/`).

## Contract form

```text
role:        <имя роли>
input:       <что на входе, в каком виде>
output:      <что на выходе, в каком формате>
reads:       <к каким источникам доступ на чтение>
writes:      <куда разрешена запись и через какой инструмент>
may:         <разрешённые действия>
must-not:    <запреты>
failure:     <поведение при невыполнимых предусловиях>
```

## Planes and authority boundaries

A decision that changes requirements, code, tests, and production at the same time does not verify itself.
Therefore authority is separated across planes:

| Plane | Who | Can write |
|---|---|---|
| Knowledge | Archcore MCP (the only writer is the orchestrator) | `.archcore/` via MCP |
| Orchestration | Orchestrator | statuses, gates, routing |
| Execution | Implementer | code, tests, worktrees |
| Verification | Reviewer / persona subagents | reports; personas only return findings |
| Delivery | human + CI | merge, deploy, branch protection |

**Invariant:** the writer in the Knowledge plane (also the Orchestrator) **is not** the sole
author of the check; verification roles are read-only and receive zero context.

## role: orchestrator (Elephant)

```text
input:   запрос пользователя, состояние репозитория, документы .archcore/
output:  классификация scope, спека/план/ADR через MCP, агрегированные findings, вердикт гейта
reads:   весь контур; субагенты видят только переданный им артефакт
writes:  .archcore/ — только через Archcore MCP (create_document/update_document/add_relation)
may:     запускать субагентов, создавать worktrees, останавливать работу на непройденном гейте
must-not: писать .archcore/*.md напрямую; признавать свою работу проверенной без независимого ревью
failure: предусловие гейта не выполнено → стоп и явный доклад (не подменять проверку рассуждением)
```

## role: designer

```text
input:   problem/outcomes, границы, ограничения
output:  SPEC.md (draft) + TRACE + ADR
reads:   источники истины, существующий код (для brownfield)
writes:  через оркестратора (MCP)
may:     предлагать варианты, фиксировать допущения и открытые вопросы
must-not: принимать решения за пользователя в спорных компромиссах; оставлять клаузы без модальности
failure: пробел, мешающий однозначности → пометить как открытый вопрос, не додумывать
```

## role: implementer

```text
input:   утверждённый план + спека
output:  код, тесты, evidence bundle
reads:   план, спека, код, playbooks
writes:  рабочая ветка/worktree
may:     менять код и тесты в рамках плана
must-not: менять спеку молча; выходить за scope плана; commit/push/merge без разрешения
failure: план и код расходятся → вернуться на design/convergence, не «дописывать» спеку под код
```

## role: reviewer / verifier

```text
input:   ветка (дифф) против .archcore/ и плана
output:  findings BLOCK/FIX/NIT + вердикт (approved | changes-requested)
reads:   код, тесты, документы, история
writes:  отчёт через MCP (process/reviews)
may:     запрашивать изменения, требовать доказательства
must-not: править код в рамках ревью; одобрять без evidence bundle
failure: не удаётся воспроизвести доказательство → BLOCK
```

## role: egm-persona (read-only subagent)

```text
input:   ровно два артефакта — абсолютный путь к спеке и файл персоны
output:  findings [BLOCK|FIX|NIT] <раздел> — <суть> — <почему> + строка вердикта (readiness)
reads:   только файл спеки (raw, read-only); код и история недоступны
writes:  ничего — findings возвращаются вызывающему агенту
may:     читать спеку целиком
must-not: читать код; смешивать фокусы персон; писать в .archcore/
failure: нет инструмента субагентов / нет спеки / нет персон → стоп (ревью не подменяется)
```

Full personas — `{{NEUTRAL_ROOT}}/agents/egm-*.md`; procedure — skill `egm-review`.
