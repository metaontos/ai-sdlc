# Канонический пакет спецификации (spec package)

Спецификация в SDD — не один файл, а **версионируемый пакет взаимосвязанных нормативных
артефактов**. Пакет — единица управления: у него один владелец, один жизненный цикл и один
набор доказательств на гейт.

Содержимое этого каталога копируется в целевой репозиторий (`{{NEUTRAL_ROOT}}/spec-package/`).

## Состав пакета

| Артефакт | Назначение | Тип в Archcore | Каталог |
|---|---|---|---|
| `SPEC.md` | нормативные требования, сценарии, контракты, критерии приёмки | `spec` | `<locus>/specs/<id>/` или `.archcore/` |
| `PLAN.md` | декомпозиция на задачи с приёмкой | `plan` | `.archcore/` (`process/plans`) |
| `DESIGN.md` / ADR | архитектурные решения и их последствия | `adr` | `.archcore/` |
| `RESEARCH.md` | пре-код ревью (Goldfish) и исследования | `research` | `.archcore/` (`process/reviews`) |
| `EVIDENCE.md` | пакет доказательств на гейт | `research` | `.archcore/` (`process/evidence`) |
| `TRACE` | типизированные связи с требованиями/кодом/тестами | relations | граф Archcore |

Шаблон спецификации — [SPEC.tmpl.md](SPEC.tmpl.md). Типы связей — [traceability.md](traceability.md).
Доказательства — [evidence-bundle.md](evidence-bundle.md).

## Жизненный цикл и статусы

Статус пакета (и каждого документа в нём) идёт по единой шкале:

```text
draft → review → approved → implemented → verified → superseded
                     │            │            │
                     └────────────┴────────────┴──► rejected (из любого состояния)
```

Правила перехода:

| Из | В | Условие входа | Обязательное доказательство |
|---|---|---|---|
| `draft` | `review` | пакет собран, есть `SPEC.md` и `TRACE` | — |
| `review` | `approved` | пре-код ревью (design gate) пройдено, `BLOCK` закрыты | отчёт Goldfish в `.archcore/` |
| `approved` | `implemented` | план утверждён, код написан, convergence пройдена | evidence bundle (тесты/линт/CI) |
| `implemented` | `verified` | review gate и независимая проверка пройдены | evidence bundle + review-отчёт |
| `verified` | `superseded` | вышла новая версия пакета или требование отменено | ссылка `supersedes` на новый пакет |

**Кодирование статуса в инструменте.** Archcore CLI оперирует грубой шкалой
(`draft`/`accepted`) — *сверить с фактической версией*. До `approved` документ хранится
как `draft`; начиная с `approved` — как `accepted`. Точный шаг жизненного цикла
(`review`/`implemented`/`verified`/`superseded`) фиксируется в поле `lifecycle:` шапки
документа и в `TRACE`. Так шкала не зависит от возможностей конкретного хоста.

## Девять стадий жизненного цикла

1. **Intake** — приём запроса, первичная классификация scope (triage).
2. **Discovery** — сбор фактов, границ, ограничений (recon, brownfield).
3. **Specification** — сборка пакета, `SPEC.md` + `TRACE`, статус `draft → review`.
4. **Architecture & design** — ADR/`DESIGN.md`, привязка решений к требованиям.
5. **Planning** — `PLAN.md`, проверяемые задачи, статус перехода `review → approved`.
6. **Implementation** — код по утверждённому плану, `approved → implemented`.
7. **Verification** — review gate + независимые проверки, `implemented → verified`.
8. **Convergence** — сведение кода и спецификации перед merge (см. ниже).
9. **Delivery & observation** — выкат, наблюдение, обратная связь в спеку
   ([observation-loop.md](observation-loop.md)).

## Стадия 8. Convergence (сведение кода и спеки)

Convergence — **обязательный явный шаг между реализацией и review/merge**. На нём
устраняется расхождение, накопленное при написании кода: код и спецификация приводятся
к взаимному соответствию **до** того, как изменение уйдёт в основную ветку.

Проверки convergence:

- каждая клауза `SPEC.md` либо реализована, либо явно отложена с причиной;
- каждая существенная ветка кода соответствует клаузе (нет «кода вне спеки»);
- связи `TRACE` восстановлены: нет orphan-требований и orphan-реализаций;
- расхождения разрешены по правилу: `code-wrong` (правим код) или `spec-wrong`
  (правим спеку через MCP, с обоснованием);
- статусы документов пакета подняты до `implemented`.

Результат convergence — запись в evidence bundle: список расхождений и как каждое закрыто.
Молчаливое расхождение кода и спеки не допускается.
