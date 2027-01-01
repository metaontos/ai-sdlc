[English](README.md) | **Русский**

# ai-sdlc — переносимый kit внедрения AI-SDLC

[![CI](https://github.com/metaontos/ai-sdlc/actions/workflows/ci.yml/badge.svg)](https://github.com/metaontos/ai-sdlc/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Универсальный набор шаблонов и скриптов для внедрения AI-SDLC
(**правила хост-агента + Archcore MCP + пакет спецификации и гейты**, опционально
Graphify / Archify) в **любой** git-репозиторий — без привязки к конкретному проекту,
языку или стеку.

Контур **агент-агностичен**: ядро процесса (пакет спецификации, трассируемость, гейты,
evidence, метрики) не зависит от хоста; раскладка под конкретный агент задаётся слоем
`template/hosts/<NAME>/` (`--host`). TRAE — эталонный адаптер.

Kit обобщён из `algoinsight-sdlc` и **консолидирует** его: единственный владелец шаблонов
процесса — `ai-sdlc`; специфика семейства `algoinsight` выражена профилем
`--profile algoinsight`, а `algoinsight-sdlc` архивирован (2026-10-28).

## Что это даёт

После применения контура в целевом репозитории агент (в любом хосте):

- планирует изменения через `.archcore/` (Archcore MCP), а не «на словах»;
- проходит пре-код Goldfish-ревью спецификации роем read-only персон (design gate);
- ведёт жизненный цикл SDD: `intake → discovery → spec → design → plan → implementation
  → convergence → verification → delivery`;
- сводит код и спеку до merge (convergence) и подтверждает результат evidence-бандлом;
- не делает `commit` / `push` / `merge` / PR / deploy без явного разрешения;
- держит существующую документацию проекта как источник истины и **не дублирует** её.

Полная методология — в [docs/methodology/sdd-methodology.md](docs/methodology/sdd-methodology.ru.md)
(теория SDD + карта «концепт → артефакт kit»); краткая операционная версия — в
[METHODOLOGY.md](METHODOLOGY.ru.md).

Практический курс (модули + лабы + самопроверки + capstone) для ролей «оператор» и
«контрибьютор» — в [docs/course/](docs/course/README.ru.md); одностраничная выжимка —
[docs/course/cheat-sheet.md](docs/course/cheat-sheet.ru.md).

## Быстрый старт

Три равнозначных входа.

### 1. Промпт в новом чате (рекомендуется)

Открой целевой репозиторий в своём хост-агенте (TRAE, Codex, opencode, …) и вставь промпт
из [PROMPT.md](PROMPT.ru.md), подставив абсолютный путь к репозиторию. Агент прочитает
[ONBOARDING.md](ONBOARDING.ru.md) и выполнит внедрение по шагам.

### 2. bootstrap.sh

```bash
# предпросмотр (ничего не пишет)
./bootstrap.sh --repo /abs/path/to/repo --dry-run

# применение (по умолчанию хост trae)
./bootstrap.sh --repo /abs/path/to/repo

# другой агентный хост (см. template/hosts/)
./bootstrap.sh --repo /abs/path/to/repo --host codex

# с профилем (напр. специфика семейства algoinsight)
./bootstrap.sh --repo /abs/path/to/repo --profile algoinsight

# целевой Baseline MWG для веб-стека (по умолчанию Widely available)
./bootstrap.sh --repo /abs/path/to/repo --baseline-target "Newly available"
```

Контур **агент-агностичен**: `--host NAME` выбирает адаптер раскладки из
`template/hosts/<NAME>/` (`trae` — эталон; `codex`/`opencode`/`pi`/`claude`/`gemini`/`generic` —
статус `verify`). Подробнее — в [template/hosts/README.md](template/hosts/README.md).

#### Режим `lite` (экспериментальный)

Для небольшого проекта с одним владельцем полный контур избыточен. Режим `lite` ставит
одно правило процесса, короткий managed-блок, MCP-конфиг Archcore и манифест:

```bash
./bootstrap.sh --repo /abs/path/to/repo --mode lite --dry-run
./bootstrap.sh --repo /abs/path/to/repo --mode lite
```

| | `full` (по умолчанию) | `lite` |
|---|---|---|
| Когда выбрать | Команда, несколько модулей, риск для данных, денег или прав | Один владелец, небольшой проект |
| Спецификация и согласие до кода | Да | Да |
| Тесты и запрет публикации без разрешения | Да | Да |
| Ревью персонами, evidence bundle, convergence | Да | Нет |
| План после приёмки | Хранится | Удаляется, спецификация остаётся |
| Профили, `--with-ci`, `--baseline-target` | Да | Нет |

Без `--mode` повторный запуск берёт режим из манифеста. Режим можно сменить в обе стороны:
установщик удалит только записанные в манифесте неизменённые файлы, а при ручных правках
откажет. В репозитории допустим один режим для всех хостов. Подробнее — в
[ONBOARDING.md](ONBOARDING.ru.md), решение — `D-k47`.

### 3. TRAE-skill

```bash
cp -R template/skill/ai-sdlc-bootstrap ~/.trae/skills/
```

Появится слэш-команда `ai-sdlc-bootstrap` в любом проекте.

## Состав

```text
README.md            этот файл
LICENSE              лицензия MIT
CONTRIBUTING.md      как участвовать и правила правки ядра
CODE_OF_CONDUCT.md   кодекс поведения (Contributor Covenant 2.1)
SECURITY.md          политика безопасности и приватное раскрытие
METHODOLOGY.md       методичка процесса (RU, переносимая)
ONBOARDING.md        runbook агента: recon → params → apply → archcore init → verify
PROMPT.md            готовый промпт для нового чата
AUDIT-PROMPT.md      промпт внешнего аудита kit (Claude / ChatGPT / Gemini)
CHECKLIST.md         критерии приёмки установки на репозиторий
DECISIONS.md         baseline-решения ядра
CHANGELOG.md         история изменений kit (Keep a Changelog / SemVer)
bootstrap.sh         идемпотентное применение контура
Makefile             обёртки: help / bootstrap / dry-run / verify / audit / drift / debt / docs-lint / risk / skills / context / lint / test
.github/             OSS-инфраструктура: шаблоны issue/PR, CI (check gates), release-заметки
tests/               регрессионные тесты на stdlib и временных репозиториях (+ golden-фикстуры раскладок хостов в tests/fixtures/)
template/
  agents-sdlc-block.md   managed-блок для AGENTS.md
  rules/sdlc-core.md     alwaysApply-правило
  rules/sdlc-gates.md    conditional-правило (gate-сценарии)
  hosts/<NAME>/          адаптер хоста: host.conf + шаблон MCP-конфига (trae — эталон)
  spec-package/          канонический пакет спецификации + статусы + convergence
  contracts/             контракты ролей и субагентов (input/output/permission)
  context/               компиляция контекста роли по scope
  metrics/               метрики SDD (trace completeness, gate pass rate, churn)
  tools/sdd_audit.py     read-only аудит трассируемости и метрик
  tools/web-legacy-scan.py  read-only скан legacy-практик веб-стека
  tools/toolkit-drift.py read-only проверка дрейфа управляемого контента
  tools/debt-ratchet.py  ratchet долга (read-only; бюджет — только по --write-budget)
  tools/docs-lint.py     read-only линт документации (битые ссылки и токены)
  tools/review-risk.py   read-only классификация риска изменений (маршрут ревью)
  tools/skill-index.py   read-only индекс скиллов (advisory-рекомендации KEEP/REVIEW/…)
  tools/context-pack.py  read-only single-call сборка контекста под scope
  playbooks/*.md         команды test/lint/build по стекам (в т.ч. web.md)
  agents/egm-*.md        персоны Goldfish-ревью (read-only)
  skill/egm-review/SKILL.md    skill Goldfish-ревью (design gate)
  profiles/<name>/       добавочный контекст профилей (напр. algoinsight)
  ci/*                   шаблоны CI и branch protection
  skill/ai-sdlc-bootstrap/SKILL.md
docs/methodology/sdd-methodology.md   полная методология SDD (теория + карта референс-реализации)
docs/course/           курс обучения (модули + лабы + самопроверки + capstone)
docs/reference/        внешние референс-материалы (оценки сторонних паков и статей)
```

## Что bootstrap кладёт в целевой репозиторий

Раскладка зависит от хоста (`--host`, по умолчанию `trae`). Ниже — для `trae`; для других
хостов каталоги правил/skill/MCP берутся из `template/hosts/<NAME>/host.conf`, а каноническое
содержимое ложится в нейтральный корень (`HOST_NEUTRAL_ROOT`).

```text
<repo>/.trae/rules/sdlc-core.md       (alwaysApply)  новый файл
<repo>/.trae/rules/sdlc-gates.md      (conditional)  новый файл
<repo>/.trae/mcp.json                 merge/create сервера archcore (абсолютные пути)
<repo>/AGENTS.md                      managed-блок ai-sdlc-toolkit
<repo>/.trae/ai-sdlc/playbooks/*.md   копия polyglot-плейбуков
<repo>/.trae/ai-sdlc/agents/egm-*.md  персоны Goldfish-ревью
<repo>/.trae/ai-sdlc/spec-package/*.md  пакет спецификации, трассируемость, evidence
<repo>/.trae/ai-sdlc/contracts/*.md   контракты ролей/субагентов
<repo>/.trae/ai-sdlc/context/*.md     компиляция контекста роли
<repo>/.trae/ai-sdlc/metrics/*.md     метрики SDD
<repo>/.trae/ai-sdlc/hosts/           README и снимок реестра hosts.conf
<repo>/.trae/ai-sdlc/manifest.json  реестр управляемых артефактов (SHA-256) для drift-проверки
<repo>/.trae/ai-sdlc/tools/sdd_audit.py  read-only аудит трассируемости/метрик
<repo>/.trae/ai-sdlc/tools/web-legacy-scan.py  read-only скан legacy-практик веб-стека
<repo>/.trae/ai-sdlc/tools/toolkit-drift.py  read-only проверка дрейфа управляемого контента
<repo>/.trae/ai-sdlc/tools/debt-ratchet.py  ratchet долга (read-only, бюджет — только по --write-budget)
<repo>/.trae/ai-sdlc/tools/docs-lint.py  read-only линт канонической документации
<repo>/.trae/ai-sdlc/tools/review-risk.py  read-only классификация риска изменений
<repo>/.trae/ai-sdlc/tools/skill-index.py  read-only индекс скиллов (advisory)
<repo>/.trae/ai-sdlc/tools/context-pack.py  read-only single-call сборка контекста
<repo>/.trae/skills/egm-review/SKILL.md  skill Goldfish-ревью
<repo>/.gitignore                     строка .sdlc-backup-*/
<repo>/.sdlc-backup-A/                бэкап затронутых файлов (состояние A)
```

С `--mode lite` ставятся только `<RULES_DIR>/ai-sdlc-lite.md`, короткий managed-блок,
MCP-конфиг, `manifest.json` и строка в `.gitignore`; бэкап состояния A создаётся как обычно.

С `--with-ci` дополнительно: `<repo>/.github/workflows/ai-sdlc-gates.yml` из шаблона.
С `--profile NAME` — добавочный контекст профиля (`template/profiles/<NAME>/`);
совпадающие файлы правил дополняются, а не заменяют базовые инварианты. `NAME` — один
компонент пути, у профиля обязателен `profile.conf`. `--doc-root` задаётся относительным
путём внутри репозитория. `--baseline-target` (токен `{{BASELINE_TARGET}}`) задаёт целевой
Baseline MWG для веб-стека; допустимы `Limited availability`, `Newly available`,
`Widely available` (по умолчанию — `Widely available`).

Все шаблоны и существующие конфиги читаются до записи файлов. Бэкап состояния A
создаётся только при первом применении и не перезаписывается; отсутствие исходного
файла также сохраняется отсутствием файла в бэкапе. Существующий одноимённый CI-workflow
сохраняется: `--with-ci` создаёт его только при отсутствии.
Управляемые пути и их родители не могут быть симлинками, в том числе для бэкапа:
установщик отказывается до записи файлов. Это ограничение действует и в dry-run.
Управляемые файлы с несколькими жёсткими ссылками (`hardlink`, `st_nlink > 1`)
также запрещены. В AGENTS допустимы отсутствие маркеров либо ровно одна пара
START перед END; повреждённые/дублированные маркеры дают отказ до записи.
Существующее файловое назначение должно быть обычным файлом: FIFO и другие
специальные типы дают отказ до открытия. Перед планированием проверяется обязательный
комплект (`required_groups` в `bootstrap.sh`): пакет спецификации, персоны, skill,
tools, playbooks, контракты, контекст, метрики и реестр. Неполный kit не устанавливается.
Платформу project-установки Graphify задаёт `HOST_GRAPHIFY_PLATFORM` выбранного адаптера.

## Чего bootstrap НЕ делает

- Не создаёт `.archcore/` — это отдельный шаг `archcore init`.
- Не трогает пользовательские skills и чужие каталоги спецификаций проекта.
  Исключение — toolkit-managed `<SKILLS_DIR>/egm-review/SKILL.md`, он обновляется из kit.
- Не ставит CI без `--with-ci`; branch protection никогда не меняет автоматически.
- Не выполняет `commit`, `push`, `merge`, PR, deploy.
- Не читает и не пишет секреты; MCP-конфиг содержит только env-ссылки и абсолютные пути.

## Требования

- `archcore` CLI в `PATH` (проверено: v0.15.9; нужен, только если хост объявляет MCP,
  т.е. `HOST_MCP_MODE != none`).
- `python3`.
- `git` (целевой каталог — рабочий git-репозиторий).
- Опционально: `graphify` (Фаза 2), `shellcheck` (lint).

`bootstrap.sh` и инструменты — POSIX/Python-stdlib, переносимы между macOS/Linux/WSL.
Цели `Makefile` используют `SHELL := /bin/bash` и POSIX-утилиты (`grep`, `mktemp`),
поэтому под нативным Windows `make` их запускай в POSIX-окружении (WSL/Git Bash),
при необходимости с явным `SHELL`, либо вызывай `python3 -m unittest discover -s tests`
напрямую.

## Фазы внедрения

- **Фаза 0:** kit (этот репозиторий).
- **Фаза 1:** rules + MCP + Archcore на каждом репозитории (см. [CHECKLIST.md](CHECKLIST.ru.md)).
- **Фаза 2:** Graphify (карта кода) и Archify (визуализация), CI и branch protection.
- **Фаза 3:** хуки хоста (`HOST_HOOKS`), multi-module topology, semantic pass.

## Обновление процесса

1. Правь шаблоны в `template/`.
   При изменении обязательного состава синхронизируй `required_groups` в `bootstrap.sh`.
2. Прогони `make test` и `make verify`, затем `bootstrap.sh` по целевым репозиториям.
3. Обнови [DECISIONS.md](DECISIONS.ru.md), если решение менялось.

`make test` проверяет регрессии всех раскладок хостов, бэкапы, сохранение CI,
симлинки, профиль, выбор Graphify-платформы, ошибки входов/метаданных аудитора
и воспроизводимость лабы 03; также hardlink, маркеры AGENTS, ошибки перечисления
подкаталогов и метрику пустых корней. `make verify` требует Archcore CLI в PATH.
Проверяются также специальные типы файлов, неполный комплект и границы Markdown-примеров,
fail-first шаблона CI при `--with-ci`, валидация токенов флагов, границы профиля и
`--doc-root`, контракт токенов шаблонов и сохранение переводов строк.
Тесты не запускают MCP-серверы и не подтверждают
живую интеграцию хостов со статусом `verify`. `make lint` при установленном ShellCheck
возвращает ошибку при провале проверки.

## Как участвовать

Проект открыт для контрибьюторов. Перед первым PR прочитайте
[CONTRIBUTING.md](CONTRIBUTING.ru.md) (правила правки ядра, локальные проверки, стиль
коммитов) и [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.ru.md).

- **Issue:** используйте готовые шаблоны —
  [bug report / feature request](https://github.com/metaontos/ai-sdlc/issues/new/choose).
- **Pull request:** форк → ветка от `main` → PR по
  [шаблону](.github/PULL_REQUEST_TEMPLATE.md). Прямой push в `main` запрещён; обычный
  маршрут — PR с зелёным CI (check `gates`).
- **Вопросы и идеи:** [Discussions](https://github.com/metaontos/ai-sdlc/discussions).
- **Безопасность:** не открывайте публичный issue — см. [SECURITY.md](SECURITY.ru.md).

Команды проверки, которые CI прогоняет на каждый PR:

```bash
make test     # регрессии установщика и инструментов
make lint     # shellcheck bootstrap.sh
```

## Лицензия

Проект распространяется по лицензии [MIT](LICENSE). Отправляя вклад, вы соглашаетесь, что
он публикуется под той же лицензией.
