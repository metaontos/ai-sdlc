---
title: <название спецификации>
status: draft            # draft | accepted | rejected — грубая шкала Archcore (сохраняется MCP)
---

# Meta

<!-- Archcore create_document/update_document сохраняет из YAML-шапки только `title`
     и `status`; остальные поля ведём здесь, в теле документа, чтобы они не терялись. -->

id: SPEC-<NNN>
lifecycle: draft         # draft | review | approved | implemented | verified | superseded | rejected
owner: <роль/человек>
created: <YYYY-MM-DD>
locus: {{DOC_ROOT}}

# Problem

<Какую проблему решаем и для кого. Одно-два предложения без решения.>

# Intended outcomes

- <наблюдаемый результат 1>
- <наблюдаемый результат 2>

# Stakeholders

- <кто зависит от решения>

# Scope

- <что входит>

# Non-goals

- <что сознательно не входит>

# Glossary

- **<термин>** — <определение без синонимов>.

# Assumptions and unknowns

- Допущение: <...>
- Открытый вопрос: <...>

# Functional requirements

Каждая клауза нормативна (модальный глагол: MUST/SHOULD/MAY), проверяема и имеет ID.

## R-001

Система MUST <...>.

## R-002

Система MUST <...>.

# Quality attributes

## Q-001

<Производительность / надёжность / безопасность / доступность — измеримо.>

# Business rules

- BR-001: <...>

# Scenarios

```gherkin
Given <контекст>
When <действие>
Then <наблюдаемый результат>
```

# Contracts

- Входы: <типы, диапазоны, единицы, состояния>.
- Выходы: <типы, диапазоны, единицы, состояния>.
- Ошибки/границы: <...>.

# Architecture impact

- Затронутые компоненты: <...>
- Принятые решения: ADR-<NNN>

# Security and privacy

- Секреты/ключи: <как не попадают в репозиторий/логи>.
- PII/приватность: <какие данные, основание, срок хранения>.
- Лицензии зависимостей: <...>
- См. security-checklist.md.

# Data and migration

- Модель данных: <...>
- Миграции и обратная совместимость: <...>

# Observability

- Метрики/логи/трейсы, по которым видно выполнение outcomes: <...>

# Acceptance criteria

- AC-001 ← R-001: <как проверяем>
- AC-002 ← R-002: <как проверяем>

# Verification plan

- Тесты: <unit/integration/e2e, где лежат>
- Ручные проверки: <...>
- Команды: см. {{NEUTRAL_ROOT}}/playbooks/

# Rollback

- Как откатить изменение и по какому сигналу.

# Trace links

- R-001 satisfies SPEC-<NNN>
- <модуль/символ> implements R-001
- <тест/символ> verifies R-001
- ADR-<NNN> refines R-001
- SPEC-<NNN> supersedes SPEC-<MMM>

> Формат и словарь связей — в traceability.md. Связи дублируются в графе Archcore
> (`add_relation`), где это поддерживается. Заполни ID и символы; удали неприменимые связи.
