[English](ONBOARDING.md) | **Русский**

# ONBOARDING — runbook агента

Пошаговое внедрение AI-SDLC в целевой репозиторий. Это **главный** документ: если
пользователь дал ссылку на kit `ai-sdlc` + промпт — следуй этому runbook.

`<kit>` — абсолютный путь к kit (`<PATH_TO_AI_SDLC>`, напр. клон `ai-sdlc`).
`<repo>` — абсолютный путь к целевому git-репозиторию.

Порядок шагов: **preflight → recon → params → dry-run → apply → archcore init → verify**.

## Шаг 0. Preflight (fail-first)

Проверь окружение до любых изменений. Если хоть одно условие не выполнено — остановись
и сообщи, чего не хватает:

```bash
archcore --version                       # нужен при HOST_MCP_MODE != none (для pi/generic — нет)
python3 --version                        # обязателен
git -C <repo> rev-parse --is-inside-work-tree   # <repo> должен быть git-репозиторием
test -f <kit>/bootstrap.sh               # kit на месте
```

Не «догадывайся» и не подставляй значения по умолчанию вместо отсутствующих обязательных
зависимостей — сообщи об ошибке сразу.
Bootstrap также проверяет обязательный комплект исходных ресурсов (`required_groups`
в `bootstrap.sh`) до планирования: неполная копия kit даёт отказ, а не успешную
установку без package/skill/tools. Восстанови отсутствующие файлы из согласованной
версии kit; не обходи проверку удалением обязательных элементов списка.

## Шаг 1. Recon (только чтение)

Собери факты о репозитории, ничего не меняя:

- **Стек(и):** наличие `package.json`, `pyproject.toml`/`setup.py`/`requirements.txt`,
  `*.xcodeproj`/`Package.swift`, `build.gradle*`/`settings.gradle*`, `Podfile`.
  Полиглот-монорепо — норма: может быть несколько стеков одновременно.
- **DOC_ROOT:** первый существующий из списка кандидатов адаптера хоста
  (`HOST_DOC_ROOT_CANDIDATES`, по умолчанию `docs/spec` → `docs`).
  Если ни одного нет — параметр останется пустым (нейтральная формулировка в правилах).
- **Существующий контур хоста:** каталоги `.trae/*` (для TRAE), `.ai-sdlc/*`, `.codex/*`,
  `.claude/*`, `.gemini/*` и MCP-конфиг выбранного хоста. На recon ничего не меняем.
  При apply управляемые правила, MCP-конфиг и `<SKILLS_DIR>/egm-review/SKILL.md`
  обновляются из kit; остальные пользовательские skills/specs/documents не затрагиваются.
- **Симлинки:** управляемые файлы, их родители и бэкап не должны быть симлинками;
  при наличии bootstrap отказывается до записи.
- **Hardlink:** управляемые файлы с `st_nlink > 1` также дают отказ до записи.
- **Типы файлов:** файловые назначения должны быть обычными файлами; FIFO и другие
  специальные типы дают отказ до открытия, в том числе в dry-run.
- **Корневой файл инструкций (`<AGENTS_FILE>`):** либо маркеров нет, либо есть ровно
  одна пара `ai-sdlc-toolkit:start/end` в правильном порядке. Иначе bootstrap
  отказывается, файл требуется исправить отдельно; повреждённые блоки не
  восстанавливаются молча.
- **CI:** есть ли `.github/workflows/`.
- **Archcore:** есть ли уже `.archcore/`.

Полезные команды (read-only):

```bash
ls -A <repo>
ls -A <repo>/<NEUTRAL_ROOT> 2>/dev/null
ls -A <repo>/<RULES_DIR> 2>/dev/null
ls -A <repo>/.github/workflows 2>/dev/null
grep -l "ai-sdlc-toolkit:start" <repo>/<AGENTS_FILE> 2>/dev/null
```

`<NEUTRAL_ROOT>`, `<RULES_DIR>`, `<AGENTS_FILE>` и `<SKILLS_DIR>` — раскладка выбранного
хоста (см. `template/hosts/README.md`); для `trae` это `.trae/ai-sdlc`, `.trae/rules`,
`AGENTS.md`, `.trae/skills`.

## Шаг 2. Params (подтверждение с пользователем)

Покажи пользователю результат recon и предложи значения параметров:

```text
PROJECT_NAME  = basename репо          (или имя от пользователя; флаг --project-name)
REPO_PATH     = <repo>
DOC_ROOT      = docs/spec | docs | <пусто>   (кандидаты адаптера хоста)
ARCHCORE_BIN  = <вывод command -v archcore>
BASELINE_TARGET = "Widely available" | "Newly available" | …   (целевой Baseline MWG для web-задач; флаг --baseline-target, токен `{{BASELINE_TARGET}}`; default "Widely available")
HOST          = trae | codex | opencode | pi | claude | gemini | generic   (адаптер раскладки; default trae)
PROFILE       = <пусто> | algoinsight | …   (набор правил/дефолтов под семейство)
CI            = нужен ли --with-ci (по умолчанию нет)
BACKUP        = да | нет   (--no-backup отключает бэкап состояния A в .sdlc-backup-A/; по умолчанию бэкап создаётся)
```

**Подожди подтверждения.** Если пользователь не уверен в `DOC_ROOT` — уточни, какая
директория является канонической документацией проекта.

> **Повторная синхронизация внедрённого репо: `--doc-root` задавай явно.**
> Авто-детект идёт по списку кандидатов адаптера хоста (`HOST_DOC_ROOT_CANDIDATES`,
> по умолчанию `docs/spec → docs`). Если в проекте есть каталог из этого списка, не
> совпадающий с исходным (напр. хостовый каталог спек), авто-детект выберет его и
> перепишет locus в `<RULES_DIR>/sdlc-core.md`, `spec-package/SPEC.tmpl.md` и
> managed-блоке `<AGENTS_FILE>` — это ложный дрейф, а не обновление контура. Значение
> для повторного прогона бери из проекта: `locus:` в `spec-package/SPEC.tmpl.md` или
> путь из `sdlc-core.md`. Пример: `--doc-root docs`.

`--host NAME` выбирает адаптер раскладки из `template/hosts/<NAME>/` (каноническое
содержимое, каталоги правил/skill, режим MCP). `trae` — эталон; остальные хосты имеют
статус `verify` — их раскладка сверяется с документацией хоста перед внедрением
(см. `template/hosts/README.md`). Неизвестный хост — fail-first, до записи файлов.

`--profile NAME` накладывает `template/profiles/<NAME>/rules/*.md` поверх базовых
правил как добавочный контекст (совпадающий файл дополняется, ядро сохраняется)
и подставляет значения по умолчанию из `profile.conf` (`DOC_ROOT_DEFAULT`,
`RUN_GRAPHIFY_INSTALL`). Для семейства TheALGOinsight (bricks/prediction/engine)
используй `--profile algoinsight`. Неизвестный профиль — fail-first, до записи файлов.

`--mode full|lite` выбирает состав контура. Без флага берётся режим из манифеста, а при
первой установке — `full`. `lite` (экспериментальный) подходит небольшому проекту с одним
владельцем; перейди на `full`, когда появляются команда, несколько модулей или риск для
данных, денег и прав. Для `lite`:

- не передавай `--profile`, `--with-ci` и `--baseline-target` — установщик откажет;
- особенности проекта (команды проверок, ограничения) запиши в `<AGENTS_FILE>` вне
  managed-блока;
- удали или переименуй собственный `ai-sdlc-lite.md`, если он отличается от шаблона;
- проверь расхождения командой `make drift REPO=<repo>` из каталога kit: в проект
  инструменты не ставятся.

Смена режима: запусти `--mode <новый> --dry-run`, проверь строки `removed`, затем повтори
без `--dry-run`. Если переход прервался, повтори ту же команду. Репозиторий с несколькими
хостами установщик не переключает. Версия kit без поддержки режимов поставит `full` поверх
`lite` — обнови kit до запуска.

## Шаг 3. Dry-run

Покажи план, ничего не записывая:

```bash
<kit>/bootstrap.sh --repo <repo> --doc-root <DOC_ROOT> [--baseline-target BL] [--host <NAME>] [--mode full|lite] [--profile <NAME>] [--project-name NAME] [--no-backup] --dry-run
```

Проверь, что печатаемый список файлов соответствует ожиданиям
(см. `DECISIONS.md` → D-k4, D-k15). На этом шаге git-статус целевого репо **не меняется**.

При повторном прогоне на уже внедрённом репо: если dry-run показывает `updated` для
`rules/sdlc-core.md`, `spec-package/SPEC.tmpl.md` или `AGENTS.md` — почти всегда это
несовпадение `DOC_ROOT` (см. предупреждение в Шаге 2), а не реальный апдейт; сверь
`--doc-root` с исходным значением проекта до `apply`.

## Шаг 4. Apply

Примени контур:

```bash
<kit>/bootstrap.sh --repo <repo> --doc-root <DOC_ROOT> [--baseline-target BL] [--host <NAME>] [--mode full|lite] [--profile <NAME>] [--project-name NAME] [--no-backup]
```

Что появится/изменится (детали — D-k4, D-k15): правила в каталоге хоста
(`<RULES_DIR>/sdlc-core.md`, `sdlc-gates.md`), MCP-конфиг хоста (merge сервера
`archcore`), managed-блок в `<AGENTS_FILE>`, каноническое содержимое в нейтральном
корне хоста — `playbooks/*.md`, `agents/egm-*.md` (4 персоны Goldfish), `spec-package/*.md`,
`contracts/*.md`, `context/*.md`, `metrics/*.md`, восемь read-only инструментов
`tools/*.py` (`sdd_audit.py`, `web-legacy-scan.py`, `toolkit-drift.py`, `debt-ratchet.py`,
`docs-lint.py`, `review-risk.py`, `skill-index.py`, `context-pack.py`); skill
`<SKILLS_DIR>/egm-review/SKILL.md`; строка `.sdlc-backup-*/` в `.gitignore`; каталог
`.sdlc-backup-A/`; в нейтральном корне также `hosts/README.md`, `hosts/hosts.conf`
и `manifest.json` (реестр управляемых артефактов — база для `toolkit-drift.py`).
С `--profile` к базовым правилам добавляется контекст профиля. Исходный бэкап
не перезаписывается (флаг `--no-backup` отключает бэкап состояния A); существующий
CI-workflow при `--with-ci` сохраняется.

Если нужен workflow-gate в CI — добавь `--with-ci`. Покажи `git status` и объясни, что изменилось.

## Шаг 5. Archcore init

Создай канонический корень документов:

```bash
cd <repo> && archcore init
```

Это создаёт `.archcore/`. Проверь, что каталог появился и MCP-сервер `archcore` в
MCP-конфиге выбранного хоста (`<HOST_MCP_PATH>`) указывает на абсолютный `--project <repo>`.

Если нужен ADR о границе документации (Archcore ↔ существующая документация) — предложи
пользователю создать его через MCP (`create_document`, статус `draft`).

## Шаг 6. Verify

Пройди [чек-лист приёмки](CHECKLIST.ru.md) по пунктам разделов «Установка» и «Поведение»:

- `make test` в `<kit>` — регрессионные проверки без запуска MCP-серверов;
- `make verify` в `<kit>` — проверка идемпотентности на временном репо, Archcore CLI обязателен;
- повторный прогон `bootstrap.sh` по `<repo>` — дерево не должно измениться
  (`git status --porcelain` пуст, кроме возможных правок пользователя);
- MCP: в сессии выбранного хоста сервер `archcore` отвечает (`list_documents`). Активация
  сервера хост-специфична (A16):
  - `claude` — `.mcp.json` объявляется как project-scope и требует одобрения: запусти
    `claude` в репозитории и одобри сервер `archcore` (либо включи
    `enableAllProjectMcpServers`); до этого `claude mcp get archcore` показывает
    `Status: Pending approval`, и `list_documents` не ответит;
  - `opencode` — при запуске CLI поднимается фоновый сервис; останови его (`opencode
    service stop`) и перезапусти сессию, чтобы перечитались правила, skill и MCP;
  - `gemini`, `codex` — перезапусти сессию хоста, чтобы перечитались `<RULES_DIR>`,
    `<SKILLS_DIR>` и MCP-конфиг.

Проверь Goldfish-слой: каноническое содержимое (`agents/egm-*.md`, skill `egm-review/`)
на месте в нейтральном корне/каталоге skill хоста. В реальной сессии хоста прогони design
gate на тестовой спеке — рой read-only субагентов формирует findings, отчёт пишется в
`.archcore/` через MCP [V]. При наличии — прогони read-only аудит
(`make audit REPO=<repo>`), чтобы снять trace completeness и orphan-детали. Проверь
процессные read-only инструменты контура: `make drift REPO=<repo>` (дрейф против
`manifest.json`), `make docs-lint REPO=<repo>`, `make debt REPO=<repo>`,
`make risk REPO=<repo>` — все должны завершиться rc=0 на свежей установке.

Отчитайся пользователю: что установлено, что осталось (Фаза 2 — Graphify/Archify, CI),
какие ручные шаги требуются (перезапуск сессии хоста для перечитывания `<RULES_DIR>`,
`<SKILLS_DIR>` и MCP).

## Вне scope ядра

Контур не устанавливает и не настраивает внешние слои, которым нужен сервер, сеть или запись в
пользовательские конфиги (`~/`). Пример — **Hindsight** (`hindsight.ai/oss`): долговременная
память агента (`retain`/`recall`/`reflect`) поверх Postgres+pgvector, ставится отдельной
командой `npx @vectorize-io/hindsight-coding-agents install <harness>`. Если пользователь
просит — подскажи установку и место в workflow, но **не встраивай** это в `bootstrap.sh`: это
нарушит инварианты ядра (zero-dependency, read-only, host-agnostic, идемпотентность) и заведёт
второй источник истины рядом с `DECISIONS.md` и спеками `.archcore`. Второй пример —
**UI UX Pro Max** (`uupm.cc`): внешний дизайн-скилл (UI-стили, палитры, UX-правила),
компаньон к web-плейбуку; ставится своим CLI (`uipro init`), а не `bootstrap.sh`. Больше —
в `hosts/README.md`, раздел «Внешние опциональные слои».

## Запреты

- Не выполняй `commit` / `push` / `merge` / PR / deploy без явного разрешения пользователя.
- Не читай `.env` и файлы с секретами.
- Не трогай пользовательские skills/specs/documents. Только toolkit-managed skill
  `<SKILLS_DIR>/egm-review/SKILL.md` обновляется из kit вместе с управляемыми правилами.
- Не правь `.archcore/` напрямую — только через MCP.
