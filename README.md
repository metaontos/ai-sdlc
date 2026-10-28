# ai-sdlc — переносимый kit внедрения AI-SDLC

Универсальный набор шаблонов и скриптов для внедрения AI-SDLC
(**TRAE Rules + Archcore + Praxis**, опционально Graphify / Archify) в **любой**
git-репозиторий — без привязки к конкретному проекту, языку или стеку.

Kit обобщён из `algoinsight-sdlc` и **консолидирует** его: единственный владелец шаблонов
процесса — `ai-sdlc`; специфика семейства `algoinsight` выражена профилем
`--profile algoinsight`, а `algoinsight-sdlc` выводится из эксплуатации.

## Что это даёт

После применения контура в целевом репозитории агент TRAE:

- планирует изменения через `.archcore/` (Archcore MCP), а не «на словах»;
- проходит пре-код Goldfish-ревью спецификации роем read-only персон (design gate);
- ведёт стандартный цикл Praxis: `triage → design → plan → tdd/debug → review → ship`;
- не делает `commit` / `push` / `merge` / PR / deploy без явного разрешения;
- держит существующую документацию проекта как источник истины и **не дублирует** её.

## Быстрый старт

Три равнозначных входа.

### 1. Промпт в новом чате (рекомендуется)

Открой целевой репозиторий в TRAE и вставь промпт из [PROMPT.md](PROMPT.md),
подставив абсолютный путь к репозиторию. Агент прочитает [ONBOARDING.md](ONBOARDING.md)
и выполнит внедрение по шагам.

### 2. bootstrap.sh

```bash
# предпросмотр (ничего не пишет)
./bootstrap.sh --repo /abs/path/to/repo --dry-run

# применение
./bootstrap.sh --repo /abs/path/to/repo

# с профилем (напр. специфика семейства algoinsight)
./bootstrap.sh --repo /abs/path/to/repo --profile algoinsight
```

### 3. TRAE-skill

```bash
cp -R template/skill/ai-sdlc-bootstrap ~/.trae/skills/
```

Появится слэш-команда `ai-sdlc-bootstrap` в любом проекте.

## Состав

```text
README.md            этот файл
METHODOLOGY.md       методичка процесса (RU, переносимая)
ONBOARDING.md        runbook агента: recon → params → apply → archcore init → verify
PROMPT.md            готовый промпт для нового чата
CHECKLIST.md         критерии приёмки установки на репозиторий
DECISIONS.md         baseline-решения ядра
bootstrap.sh         идемпотентное применение контура
Makefile             обёртки: help / bootstrap / dry-run / verify / lint
template/
  agents-sdlc-block.md   managed-блок для AGENTS.md
  rules/sdlc-core.md     alwaysApply-правило
  rules/sdlc-gates.md    conditional-правило (gate-сценарии)
  mcp.json.tmpl          шаблон .trae/mcp.json (сервер archcore)
  playbooks/*.md         команды test/lint/build по стекам
  agents/egm-*.md        персоны Goldfish-ревью (read-only)
  skill/egm-review/SKILL.md    skill Goldfish-ревью (design gate)
  profiles/<name>/       профили-переопределения (напр. algoinsight)
  ci/*                   шаблоны CI и branch protection
  skill/ai-sdlc-bootstrap/SKILL.md
docs/staging/            спека и план самой сборки kit
```

## Что bootstrap кладёт в целевой репозиторий

```text
<repo>/.trae/rules/sdlc-core.md       (alwaysApply)  новый файл
<repo>/.trae/rules/sdlc-gates.md      (conditional)  новый файл
<repo>/.trae/mcp.json                 merge/create сервера archcore (абсолютные пути)
<repo>/AGENTS.md                      managed-блок ai-sdlc-toolkit
<repo>/.trae/ai-sdlc/playbooks/*.md   копия polyglot-плейбуков
<repo>/.trae/ai-sdlc/agents/egm-*.md  персоны Goldfish-ревью
<repo>/.trae/skills/egm-review/SKILL.md  skill Goldfish-ревью
<repo>/.gitignore                     строка .sdlc-backup-*/
<repo>/.sdlc-backup-A/                бэкап затронутых файлов (состояние A)
```

С `--with-ci` дополнительно: `<repo>/.github/workflows/ai-sdlc-gates.yml` из шаблона.
С `--profile NAME` — переопределения профиля (`template/profiles/<NAME>/`).

## Чего bootstrap НЕ делает

- Не создаёт `.archcore/` — это отдельный шаг `archcore init`.
- Не трогает существующие `.trae/skills/`, `.trae/specs/`, `.trae/documents/`.
- Не ставит CI и branch protection без флага `--with-ci`.
- Не выполняет `commit`, `push`, `merge`, PR, deploy.
- Не читает и не пишет секреты; MCP-конфиг содержит только env-ссылки и абсолютные пути.

## Требования

- `archcore` CLI в `PATH` (проверено: v0.13.1).
- `python3`.
- `git` (целевой каталог — рабочий git-репозиторий).
- Опционально: `graphify` (Фаза 2), `shellcheck` (lint).

## Фазы внедрения

- **Фаза 0:** kit (этот репозиторий).
- **Фаза 1:** rules + MCP + Archcore на каждом репозитории (см. [CHECKLIST.md](CHECKLIST.md)).
- **Фаза 2:** Graphify (карта кода) и Archify (визуализация), CI и branch protection.
- **Фаза 3:** TRAE hooks, multi-module topology, semantic pass.

## Обновление процесса

1. Правь шаблоны в `template/`.
2. Прогони `bootstrap.sh` по целевым репозиториям.
3. Обнови [DECISIONS.md](DECISIONS.md), если решение менялось.
