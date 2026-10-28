# ONBOARDING — runbook агента

Пошаговое внедрение AI-SDLC в целевой репозиторий. Это **главный** документ: если
пользователь дал ссылку на kit `ai-sdlc` + промпт — следуй этому runbook.

`<kit>` — абсолютный путь к kit (по умолчанию `/Users/aleksandrelizarov/Documents/ai-sdlc`).
`<repo>` — абсолютный путь к целевому git-репозиторию.

Порядок шагов: **preflight → recon → params → dry-run → apply → archcore init → verify**.

## Шаг 0. Preflight (fail-first)

Проверь окружение до любых изменений. Если хоть одно условие не выполнено — остановись
и сообщи, чего не хватает:

```bash
archcore --version                       # обязателен, должен быть в PATH
python3 --version                        # обязателен
git -C <repo> rev-parse --is-inside-work-tree   # <repo> должен быть git-репозиторием
test -f <kit>/bootstrap.sh               # kit на месте
```

Не «догадывайся» и не подставляй значения по умолчанию вместо отсутствующих обязательных
зависимостей — сообщи об ошибке сразу.

## Шаг 1. Recon (только чтение)

Собери факты о репозитории, ничего не меняя:

- **Стек(и):** наличие `package.json`, `pyproject.toml`/`setup.py`/`requirements.txt`,
  `*.xcodeproj`/`Package.swift`, `build.gradle*`/`settings.gradle*`, `Podfile`.
  Полиглот-монорепо — норма: может быть несколько стеков одновременно.
- **DOC_ROOT:** первый существующий из `docs/spec` → `.trae/specs` → `docs`.
  Если ни одного нет — параметр останется пустым (нейтральная формулировка в правилах).
- **Существующие `.trae/*`:** есть ли `.trae/skills/`, `.trae/specs/`, `.trae/documents/`,
  `.trae/mcp.json`, `.trae/rules/`. Их содержимое **не трогаем**.
- **AGENTS.md:** есть ли файл и есть ли в нём маркеры `ai-sdlc-toolkit:start/end`.
- **CI:** есть ли `.github/workflows/`.
- **Archcore:** есть ли уже `.archcore/`.

Полезные команды (read-only):

```bash
ls -A <repo>
ls -A <repo>/.trae 2>/dev/null
ls -A <repo>/.github/workflows 2>/dev/null
grep -l "ai-sdlc-toolkit:start" <repo>/AGENTS.md 2>/dev/null
```

## Шаг 2. Params (подтверждение с пользователем)

Покажи пользователю результат recon и предложи значения параметров:

```text
PROJECT_NAME  = basename репо          (или имя от пользователя)
REPO_PATH     = <repo>
DOC_ROOT      = docs/spec | .trae/specs | docs | <пусто>
ARCHCORE_BIN  = <вывод command -v archcore>
PROFILE       = <пусто> | algoinsight | …   (набор правил/дефолтов под семейство)
CI            = нужен ли --with-ci (по умолчанию нет)
```

**Подожди подтверждения.** Если пользователь не уверен в `DOC_ROOT` — уточни, какая
директория является канонической документацией проекта.

`--profile NAME` накладывает `template/profiles/<NAME>/rules/*.md` поверх базовых
правил и подставляет значения по умолчанию из `profile.conf` (`DOC_ROOT_DEFAULT`,
`RUN_GRAPHIFY_INSTALL`). Для семейства TheALGOinsight (bricks/prediction/engine)
используй `--profile algoinsight`. Неизвестный профиль — fail-first, до записи файлов.

## Шаг 3. Dry-run

Покажи план, ничего не записывая:

```bash
<kit>/bootstrap.sh --repo <repo> --doc-root <DOC_ROOT> [--profile <NAME>] --dry-run
```

Проверь, что печатаемый список файлов соответствует ожиданиям
(см. `DECISIONS.md` → D-k4). На этом шаге git-статус целевого репо **не меняется**.

## Шаг 4. Apply

Примени контур:

```bash
<kit>/bootstrap.sh --repo <repo> --doc-root <DOC_ROOT> [--profile <NAME>]
```

Что появится/изменится (детали — D-k4):
`.trae/rules/sdlc-core.md`, `.trae/rules/sdlc-gates.md`, `.trae/mcp.json` (merge сервера
`archcore`), managed-блок в `AGENTS.md`, `.trae/ai-sdlc/playbooks/*.md`,
`.trae/ai-sdlc/agents/egm-*.md` (4 персоны Goldfish), `.trae/skills/egm-review/SKILL.md`,
строка `.sdlc-backup-*/` в `.gitignore`, каталог `.sdlc-backup-A/`. С `--profile` поверх
базовых правил накладываются правила профиля.

Если нужен workflow-gate в CI — добавь `--with-ci`. Покажи `git status` и объясни, что изменилось.

## Шаг 5. Archcore init

Создай канонический корень документов:

```bash
cd <repo> && archcore init
```

Это создаёт `.archcore/`. Проверь, что каталог появился и MCP-сервер `archcore` в
`.trae/mcp.json` указывает на абсолютный `--project <repo>`.

Если нужен ADR о границе документации (Archcore ↔ существующая документация) — предложи
пользователю создать его через MCP (`create_document`, статус `draft`).

## Шаг 6. Verify

Пройди `<kit>/CHECKLIST.md` по пунктам раздела «Установка» и «Поведение»:

- `make verify` в `<kit>` — проверка идемпотентности на временном репо;
- повторный прогон `bootstrap.sh` по `<repo>` — дерево не должно измениться
  (`git status --porcelain` пуст, кроме возможных правок пользователя);
- MCP: в сессии TRAE сервер `archcore` отвечает (`list_documents`).

Проверь Goldfish-слой: `.trae/ai-sdlc/agents/egm-*.md` и `.trae/skills/egm-review/`
на месте. В реальной сессии TRAE прогони design gate на тестовой спеке — рой
read-only субагентов формирует findings, отчёт пишется в `.archcore/` через MCP [V].

Отчитайся пользователю: что установлено, что осталось (Фаза 2 — Graphify/Archify, CI),
какие ручные шаги требуются (перезапуск сессии TRAE для перечитывания `.trae/rules`,
`.trae/skills/` и MCP).

## Запреты

- Не выполняй `commit` / `push` / `merge` / PR / deploy без явного разрешения пользователя.
- Не читай `.env` и файлы с секретами.
- Не трогай существующие `.trae/skills/`, `.trae/specs/`, `.trae/documents/`.
- Не правь `.archcore/` напрямую — только через MCP.
