---
description: Правила AI-SDLC gates — применять при планировании изменения, convergence, review перед merge, release/deploy
globs:
alwaysApply: false
---

# SDLC Gates

## When to apply

- Просьба «спланировать изменение / сделать фичу / реализовать X».
- Просьба «свести код и спеку / провести review / проверить код» перед merge.
- Просьба «подготовить к release / сделать deploy».

## Gates

1. **Design gate:** для `standard`/`complex` до утверждения спецификации запусти Goldfish-ревью
   (skill `egm-review`) — рой read-only субагентов-персон. Отчёт об исследовании должен
   существовать в `.archcore/` (через Archcore MCP). Findings уровня `BLOCK` закрываются
   до перехода к plan gate; если инструмент субагентов недоступен — ревью не подменяется
   рассуждением в общем контексте, работа останавливается.
2. **Spec approval gate:** спецификация утверждается пользователем; статус пакета
   `review → approved` (см. `{{NEUTRAL_ROOT}}/spec-package/README.md`).
3. **Plan gate:** до изменения более одного файла должен существовать план в `.archcore/`
   (через Archcore MCP), утверждённый пользователем.
4. **Convergence gate:** перед review — явное сведение кода и спецификации: каждая клауза
   реализована или отложена с причиной; orphan-связей нет; расхождения разрешены
   `code-wrong`/`spec-wrong`. Результат — запись в evidence bundle.
5. **Review gate:** перед merge/PR — пост-код review процедурой адаптера хоста
   (`{{REVIEW_SKILL}}`; при `none` — описанная ниже встроенная процедура):
   (1) код и качество (spec match, lint/format/typecheck, tests, edges, security, scope);
   (2) соответствие каноническим документам — сравнение branch против `.archcore/`
   в обе стороны: `code-wrong` (код нарушает документ) / `spec-wrong` (документ устарел);
   (3) структурная проверка (Graphify MCP/CLI, либо явный fallback grep с оговоркой в отчёте).
   Маршрут и предварительный скоринг изменений — read-only
   `python3 {{NEUTRAL_ROOT}}/tools/review-risk.py --repo . [--base <ref>] --strict`
   (без `--base` — охват рабочего дерева, включая неотслеживаемые файлы).
   Необязательно: внешний ревью-движок (например, `ocr` из Open Code Review) может поставлять
   машинно-читаемые findings с привязкой к строкам (`--format json`), в том числе в режиме
   делегирования, когда ревью исполняет сам хост-агент, а движок даёт только выбор файлов и
   правила. Процесс, формат и вердикт остаются за review-skill; findings вкладываются в
   evidence bundle как `artefact`, непокрытое движком — в `OPEN ITEMS`. Ядро работает и без
   движка: внешняя зависимость и настроенный LLM не требуются.
6. **Security/privacy/licensing gate:** проверь секреты, PII и лицензии зависимостей
   (`{{NEUTRAL_ROOT}}/spec-package/security-checklist.md`). Найденный секрет или
   незакрытая PII-проблема — `BLOCK`.
7. **Approval gate:** `commit`/`push`/`merge`/`deploy` — только с явного разрешения пользователя.
8. **CI gate:** merge в основную ветку — только через CI green + branch protection,
   без прямой записи в основную ветку. Обязательные read-only проверки контура
   (поставляются в `{{NEUTRAL_ROOT}}/tools/`): `toolkit-drift.py --repo . --strict`
   (дрейф управляемого контента против `manifest.json`), `docs-lint.py --repo . --strict`
   (битые ссылки и неотрендеренные токены), `debt-ratchet.py --repo . --strict`
   (ratchet структурного долга). Закомментированные шаги — в шаблоне CI
   (`ci/sdlc-gates.yml.tmpl`, кладётся `bootstrap.sh --with-ci`).
9. **Observation gate:** после выката — замкнуть наблюдение в спеку
   (`{{NEUTRAL_ROOT}}/spec-package/observation-loop.md`): сигналы, объявленные в спеке,
   проверены; дрейф оформлен как новый пакет, а не «тихая» правка кода.

**Evidence bundle** обязателен на design/implement/review/security/release;
формат — `{{NEUTRAL_ROOT}}/spec-package/evidence-bundle.md`, хранение — `.archcore/`
(`process/evidence`) через MCP.

Разграничение: `egm-review` (design gate) — **пре-код**, ревью спецификации; процедура
`{{REVIEW_SKILL}}` (review gate, при `none` — встроенная) — **пост-код**, ревью реализации
перед merge.

## Report format (review)

`BLOCK: <must fix>` / `FIX: <should fix>` / `NIT: <optional>`.
BLOCK закрываются до merge; FIX — закрываются или явно откладываются с причиной.
