---
name: ai-sdlc-bootstrap
description: Внедрить AI-SDLC (TRAE Rules + Archcore + Praxis) в текущий git-репозиторий через переносимый kit ai-sdlc. Используй, когда пользователь просит «внедри AI-SDLC», «настрой AI-SDLC», «онбординг AI-SDLC», либо даёт ссылку на kit ai-sdlc с промптом.
---

# AI-SDLC bootstrap

Внедряет переносимый контур AI-SDLC в целевой git-репозиторий по kit `ai-sdlc`.
Контур агент-агностичен: раскладка задаётся адаптером хоста (`--host`, по умолчанию `trae`).

## Расположение kit

По умолчанию kit — `/Users/aleksandrelizarov/Documents/ai-sdlc`.
Если путь другой, уточни его у пользователя. В командах ниже он обозначен `<kit>`.

## Установка skill (один раз)

```bash
cp -R <kit>/template/skill/ai-sdlc-bootstrap <SKILLS_DIR>
```

`<SKILLS_DIR>` — каталог процедур/skill выбранного хоста (для TRAE — `~/.trae/skills/`).

## Порядок работы

1. Прочитай `<kit>/ONBOARDING.md` и следуй ему как runbook — он главный.
2. Определи целевой репозиторий (по умолчанию — текущий рабочий каталог).
3. Выполни preflight: `archcore --version`, `python3 --version`,
   `git -C <repo> rev-parse --is-inside-work-tree`.
4. Проведи recon: стеки, `DOC_ROOT`, существующий контур установленного хоста, наличие CI.
5. Подтверди параметры с пользователем (включая `HOST`; см. `template/hosts/README.md`).
6. Запусти `<kit>/bootstrap.sh --repo <repo> [--host <NAME>] --dry-run`, покажи план, затем примени.
7. Инициализируй Archcore: `archcore init` в репозитории (создаёт `.archcore/`).
8. Верифицируй по `<kit>/CHECKLIST.md` и отчитайся о результате.

## Запреты

- Не выполняй `commit` / `push` / `merge` / PR / deploy без явного разрешения.
- Не читай `.env` и файлы с секретами.
- Не трогай пользовательские skills/specs/documents установленного хоста.
  Исключение — toolkit-managed `<SKILLS_DIR>/egm-review/SKILL.md`, обновляемый из kit.
