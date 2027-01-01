[English](agent-skills.md) | **Русский**

# Референс: `addyosmani/agent-skills`

Внешний референс-материал (уровень документации — D-k24). **Не часть kit** и не его
зависимость; документ фиксирует оценку и снимает повторяющийся вопрос «подключать ли этот
пак к контуру». Решение — D-k32.

- Источник: <https://github.com/addyosmani/agent-skills> (MIT, «production-grade
  engineering skills for AI coding agents»).
- Состав: 25 Markdown-скиллов (24 lifecycle + мета-скилл `using-agent-skills`) и девять
  слэш-команд — `/spec`, `/plan`, `/build`, `/test`, `/constraints`, `/review`, `/webperf`,
  `/code-simplify`, `/ship`.
- Поставка: `npx skills add addyosmani/agent-skills` (skills CLI, 70+ агентов) либо нативные
  плагины/маркетплейсы хостов; инструкции по хостам — `docs/<host>-setup.md` в самом паке.

## Слой, а не дубликат kit

`agent-skills` — **контент-пак знаний** («как делать хорошо»): скиллы, шаги, гейты,
анти-рационализационные таблицы. Kit `ai-sdlc` — **установщик и governance контура**:
рендер шаблонов с токенами, managed-блок `AGENTS.md`, адаптеры хостов (`template/hosts/`),
канонические документы в Archcore, пакет спецификации, девять гейтов, evidence bundle,
read-only инструменты, регрессионные тесты.

Совпадение — по темам, расхождение — по механике: почти все темы пака уже закрыты слоями
контура или средой.

## Карта «их скилл → наш слой»

| `agent-skills` | Ближайший эквивалент | Статус |
|---|---|---|
| `using-agent-skills` (мета-роутер) | triage-skill хост-агента + triage-таблица в `rules/sdlc-core.md` | дублирует |
| `interview-me`, `idea-refine` | triage-skill хост-агента (scope `vague`), skill `brainstorming` | дублирует |
| `spec-driven-development` (PRD, `CONSTRAINTS.md`) | design-skill хост-агента + `spec-package/` + Archcore | дублирует; расходятся по locus |
| `constraint-driven-development` | `rules/sdlc-core.md`, `CHECKLIST.md` | дублирует |
| `planning-and-task-breakdown` | plan-skill хост-агента + `spec-package/` | дублирует |
| `incremental-implementation`, `git-workflow-and-versioning` | tdd-skill хост-агента, atomic-commit-discipline | дублирует |
| `test-driven-development` | tdd-skill хост-агента (+ одноимённый скилл среды) | дублирует |
| `doubt-driven-development` (fresh-context ревью) | Goldfish / `egm-review` (D-k9) | дублирует; в kit строже (рой персон) |
| `code-review-and-quality`, `code-simplification` | review-skill хост-агента, `TRAE-code-review`, coderabbit | дублирует (кроме `code-simplification`) |
| `debugging-and-error-recovery` | debug-skill хост-агента, `TRAE-debugger` | дублирует |
| `security-and-hardening` | `spec-package/security-checklist.md` (D-k23) | дублирует |
| `documentation-and-adrs` | Archcore `create_document`, `DECISIONS.md` | дублирует |
| `ci-cd-and-automation` | `template/ci/*`, CI gate №8 (`rules/sdlc-gates.md`) | дублирует |
| `context-engineering` | `template/context/compilation.md` | дублирует |
| `observability-and-instrumentation` | `spec-package/observation-loop.md` | частично: цикл дрейфа есть, телеметрии нет |
| `performance-optimization`, `browser-testing-with-devtools` | плагин chrome-devtools, MWG (D-k31) | вне kit; покрыто средой |
| `frontend-ui-engineering`, `api-and-interface-design`, `deprecation-and-migration` | — (Impeccable — смежное, D-k14) | **не покрыто** |
| setup-док по хостам | `template/hosts/` | та же цель, другой механизм |

## Уникальные темы

Покрытия нет у трёх **доменных** тем: UI-инжиниринг (компоненты, дизайн-системы, WCAG),
API/interface-дизайн (contract-first, Hyrum's Law), упрощение и deprecation/миграция кода.
Это доменные скиллы, а не процесс; kit их не поставляет осознанно.

## Если тема нужна в конкретном проекте

Подключать точечно и вне шаблонов kit, на уровне проекта:

```bash
npx skills add addyosmani/agent-skills --skill frontend-ui-engineering
```

Вендоринг всего пака в `template/` отвергнут (D-k32): расхождение по locus спецификации,
две модели гейтов, второй мета-роутер, дублирование host-слоя, сопровождение чужого контента.

## См. также

- `DECISIONS.md` — D-k32 (решение), D-k24 (уровни документации), D-k9 (Goldfish), D-k14 (Impeccable).
