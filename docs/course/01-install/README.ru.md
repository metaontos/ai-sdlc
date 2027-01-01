[English](README.md) | **Русский**

# Модуль 01 — Установка контура

Практический модуль: применение контура `ai-sdlc` к целевому git-репозиторию и его
верификация. Опирается на [ONBOARDING.md](../../../ONBOARDING.ru.md) и
[bootstrap.sh](../../../bootstrap.sh).

## Цели обучения

- Освоить флаги `bootstrap.sh` и его fail-first preflight.
- Понимать идемпотентность применения и назначение бэкапа состояния A.
- Разбираться в слое хостов (`template/hosts/`): контракт, `host.conf`, реестр, токены.
- Выполнить полный цикл: `--dry-run` → apply → `archcore init` → verify.
- Знать, чего bootstrap **не делает**, и что проверяет [CHECKLIST.md](../../../CHECKLIST.ru.md).

## Предпосылки

- Пройден модуль [00-orientation](../00-orientation/README.ru.md).
- `archcore` CLI в `PATH` (проверено: v0.15.9), `python3`, `git`.
- Целевой каталог — рабочий git-репозиторий.
- Опционально: `shellcheck` (для `make lint`), `graphify` (Фаза 2).

## Урок 1. bootstrap.sh

`bootstrap.sh` — идемпотентное применение контура. Обязательный флаг — `--repo PATH`
(абсолютный путь к целевому git-репозиторию); без него скрипт падает.

**Флаги** (из заголовка скрипта):

| Флаг | Назначение |
|---|---|
| `--repo PATH` | целевой git-репозиторий (**обязателен**) |
| `--host NAME` | адаптер из `template/hosts/` (по умолчанию `trae`) |
| `--project-name NAME` | имя проекта (по умолчанию — basename репозитория) |
| `--doc-root PATH` | каноническая документация (относительный путь; по умолчанию — авто-детект) |
| `--baseline-target BL` | целевой Baseline MWG (токен `{{BASELINE_TARGET}}`; напр. `Newly available`) |
| `--profile NAME` | профиль из `template/profiles/<NAME>` (один компонент пути; напр. `algoinsight`) |
| `--with-ci` | дополнительно положить workflow в `.github/workflows/` |
| `--dry-run` | показать план, ничего не записывать |
| `--no-backup` | не сохранять состояние A в `.sdlc-backup-A/` |

**Fail-first preflight** (до любых записей): нужен каталог `template/`, шаблоны
`agents-sdlc-block.md`, `rules/sdlc-core.md`, `rules/sdlc-gates.md`, наличие `python3`,
наличие `archcore` в `PATH`, существующий git-репозиторий. Неизвестный хост или профиль
тоже дают fail-first — до записи в целевой репозиторий.

**Авто-детект `DOC_ROOT`** — первый существующий из кандидатов адаптера хоста
(`HOST_DOC_ROOT_CANDIDATES`; по умолчанию `docs/spec` → `docs`); если ничего нет —
берётся `DOC_ROOT_DEFAULT` профиля или остаётся пустым (нейтральная формулировка в правилах).

**Идемпотентность.** Каждая запись возвращает `created` / `updated` / `unchanged`.
Повторный прогон по неизменённому репозиторию не меняет дерево (`git status --porcelain` пуст).

**Бэкап состояния A.** Исходные версии существующих управляемых файлов из плана
сохраняются в `.sdlc-backup-A/` только при первом apply. Отсутствующий исходный файл
остаётся отсутствующим в бэкапе. Повторный apply не перезаписывает A.
Строка `.sdlc-backup-*/` добавляется в `.gitignore`; `--no-backup` пропускает бэкап.
Управляемые пути, их родители и бэкап не могут быть симлинками — отказ до записи.

**Чего bootstrap НЕ делает** (из [README.md](../../../README.ru.md)):

- не создаёт `.archcore/` — это отдельный шаг `archcore init`;
- не выполняет `commit` / `push` / `merge` / PR / deploy;
- не ставит CI без `--with-ci`; branch protection автоматически не меняет;
- не трогает пользовательские skills/specs/documents, кроме toolkit-managed
  `<SKILLS_DIR>/egm-review/SKILL.md`, обновляемого из kit;
- не читает и не пишет секреты (MCP-конфиг — только env-ссылки и абсолютные пути).

## Урок 2. Хосты (agent-agnostic)

Ядро процесса агент-агностично. Раскладку задаёт адаптер `template/hosts/<NAME>/`
([template/hosts/README.md](../../../template/hosts/README.md)).

**Контракт хоста** — шесть возможностей (степень обязательности в скобках):

| # | Возможность | Обязательность |
|---|---|---|
| 1 | постоянные инструкции | обязательна |
| 2 | переиспользуемые процедуры | обязательна |
| 3 | инструменты/MCP | обязательна |
| 4 | изолированные субагенты | нужна для design gate |
| 5 | хуки/автоматизация | опциональна |
| 6 | внешний CI/CD | обязательна |

**`host.conf`** (строки `KEY=VALUE`):

```text
HOST_NAME            имя хоста (= имя каталога)
HOST_STATUS          reference | verify
HOST_NEUTRAL_ROOT    куда класть каноническое содержимое
HOST_RULES_DIR       каталог файлов правил
HOST_SKILLS_DIR      каталог процедур/skill
HOST_AGENTS_FILE     файл managed-блока правил (AGENTS.md | CLAUDE.md | …)
HOST_RULE_FRONTMATTER  trae | claude | none — формат YAML-шапки правил
HOST_DOC_ROOT_CANDIDATES  кандидаты авто-детекта DOC_ROOT
HOST_MCP_PATH        путь MCP-конфига в целевом репозитории
HOST_MCP_TEMPLATE    шаблон MCP-конфига (путь относительно template/)
HOST_MCP_MODE        merge-json | write-file | merge-toml | none
HOST_MCP_JSON_KEY    ключ-контейнер серверов: mcpServers | mcp
HOST_MCP_JSON_UNION  ключи-списки для объединения (опц.)
HOST_SUBAGENTS       yes | no | verify
HOST_HOOKS           <фаза/механизм>
HOST_GRAPHIFY_PLATFORM платформа project-установки Graphify
```

**Реестр** `template/hosts/hosts.conf`:
`HOSTS="trae codex opencode pi claude gemini generic"`; README и снимок
реестра копируются в `<NEUTRAL_ROOT>/hosts/`. `trae` — эталон
(`reference`), остальные — `verify`: их раскладка сверяется с документацией хоста.

**Токены рендера** (подставляются в шаблоны): `{{PROJECT_NAME}}`, `{{REPO_PATH}}`,
`{{ARCHCORE_BIN}}`, `{{DOC_ROOT}}`, `{{BASELINE_TARGET}}`, `{{HOST}}`, `{{HOST_STATUS}}`,
`{{NEUTRAL_ROOT}}`, `{{RULES_DIR}}`, `{{SKILLS_DIR}}`. Правила `sdlc-core.md`/`sdlc-gates.md` —
общий источник для всех хостов; адаптер задаёт только **каталог**.

## Урок 3. archcore init + MCP + верификация

После apply — отдельный шаг создания канонического корня:

```bash
cd "$SANDBOX" && archcore init      # создаёт .archcore/
```

**MCP.** В `.trae/mcp.json` появляется сервер `archcore` с абсолютными `command` и
`--project <repo>` (режим `merge-json`: `mcpServers` дополняется, существующие ключи
сохраняются). MCP-конфиг не содержит секретов.

**Верификация** — по [CHECKLIST.md](../../../CHECKLIST.ru.md), разделы «Установка» и
«Поведение». Ключевые автоматические проверки:

```bash
make -C "$KIT" test          # регрессии без запуска MCP-серверов
make -C "$KIT" verify        # идемпотентность, Archcore CLI обязателен в PATH
make -C "$KIT" lint          # shellcheck, если установлен
make -C "$KIT" audit REPO="$SANDBOX"   # read-only аудит трассируемости
```

**Требуется перезапуск сессии хоста** для перечитывания `.trae/rules`, `.trae/skills/` и MCP.

## Ключевые артефакты и ссылки

| Артефакт | Путь | Назначение |
|---|---|---|
| bootstrap | [bootstrap.sh](../../../bootstrap.sh) | применение контура |
| Runbook | [ONBOARDING.md](../../../ONBOARDING.ru.md) | порядок шагов |
| Чек-лист | [CHECKLIST.md](../../../CHECKLIST.ru.md) | приёмка установки |
| Реестр хостов | [template/hosts/hosts.conf](../../../template/hosts/hosts.conf) | `HOSTS="trae codex opencode pi claude gemini generic"` |
| Адаптер TRAE | [template/hosts/trae/host.conf](../../../template/hosts/trae/host.conf) | эталон |
| Слой хостов | [template/hosts/README.md](../../../template/hosts/README.md) | контракт и интерфейс |
| Правила ядра | [template/rules/sdlc-core.md](../../../template/rules/sdlc-core.md) | alwaysApply |
| Предыдущий модуль | [../00-orientation/README.md](../00-orientation/README.ru.md) | recon, модель |

## Типичные ошибки

- **Запускать без `--repo`.** Флаг обязателен — скрипт остановится сразу.
- **Ожидать создания `.archcore/` от bootstrap.** Это отдельный шаг `archcore init`.
- **Забыть перезапустить сессию хоста.** Без перезапуска новые rules/skills/MCP не подхватятся.
- **Игнорировать preflight-сбой.** Если `archcore`/`python3` недоступны — сначала поставь их.
- **Путать идемпотентность с сохранением ручных правок ядра.** Неизменённое дерево
  остаётся неизменным; правки managed-блока, управляемых правил и skill заменяются
  шаблонами kit. Пользовательский контент вне управляемых областей сохраняется.
- **Трогать пользовательские skills/specs/documents вручную.** Допустим только
  согласованный apply управляемых файлов kit; `.archcore/` не удаляется.
