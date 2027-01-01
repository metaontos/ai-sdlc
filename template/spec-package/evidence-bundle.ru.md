[English](evidence-bundle.md) | **Русский**

# Evidence bundle — доказательства на гейт

Завершение этапа в SDD подтверждается **доказательствами**, а не утверждением агента.
Evidence bundle — один артефакт на гейт, собранный из проверяемых источников.

Хранится в `.archcore/` (`process/evidence`), тип `evidence`, через Archcore MCP.
Доказательства **must be reproducible**: по ним другой человек/агент повторяет результат.

## Что входит

| Категория | Минимум | Пример |
|---|---|---|
| Тесты | команда + результат | `uv run pytest -q → 128 passed` |
| Линт / типы | команда + результат | `ruff check . → clean` |
| Сборка | команда + результат | `pnpm build → ok` |
| CI | ссылка на run | `https://github.com/.../actions/runs/<id>` |
| Ручные проверки | шаги + наблюдаемый эффект | скриншот, вывод, лог |
| Трассируемость | результат `sdd_audit.py --trace` | orphans: 0 |
| Безопасность | результат сканирования | `gitleaks → no leaks` |

## Формат

```text
EVIDENCE: <gate: design|plan|implement|review|security|release>
SPEC: SPEC-<NNN> (lifecycle=<state>)
DATE: <YYYY-MM-DD>

CHECKS
- <check-id>: <команда> → <результат> (artefact: <путь/ссылка>)

TRACE
- orphans: <n>; uncovered requirements: <n>

SECURITY
- secrets: <none|findings>; licenses: <ok|findings>; privacy: <notes>

OPEN ITEMS
- <что не проверено и почему>
```

## Признание доказательства

- Доказательство принимается, если его **можно воспроизвести** и оно получено
  **не тем же действием**, что проверяется (проверка проверяющего — см. ниже).
- Отсутствие обязательного доказательства = гейт **не пройден**, даже если «всё работает».
- `OPEN ITEMS` без причины = `BLOCK`.

## Проверка проверяющего

Автор изменения не может единолично признать своё доказательство достаточным:

- design gate — изолированные субагенты-персоны (Goldfish), нулевой контекст;
- review gate — независимый проход review-skill против ветки, а не против намерения;
- для `complex` — отдельная persona/evaluator, не участвовавшая в реализации.
