# AI-SDLC portable kit — дизайн

Дата: 2026-10-19
Статус: proposed (ожидает утверждения пользователя)
Область: `/Users/aleksandrelizarov/Documents/ai-sdlc` (новый репозиторий-ядро)

## Цель

Создать **переносимый, project-agnostic** набор, который позволяет агенту TRAE внедрить
AI-SDLC (TRAE Rules + Archcore + Praxis, опц. Graphify/Archify) в **любой** git-репозиторий
по одной ссылке на kit + промпту, и переиспользовать одно и то же ядро для будущих проектов.

Мотивация: существующий `algoinsight-sdlc` — рабочий, но привязан к трём репозиториям
`algoinsight` (timeframe literals, `algo-marketdata`, locus-пути). Нужен обобщённый вариант,
который не ломает `algoinsight-sdlc` и работает в полиглот-монорепо вроде NeuroSoul
(iOS/Android/Kotlin/Node/Python).

## Решения

### D-k1. Позиционирование ядра

`ai-sdlc` — **универсальное ядро** шаблонов процесса. `algoinsight-sdlc` остаётся рабочим
частным случаем и **не модифицируется** в этой задаче. Универсальные части выносятся
и переобобщаются; `algoinsight`-специфика (MOEX timeframes, record-модели, «три репо»)
в ядро **не переносится**.

### D-k2. Проект-агностичность через параметры + авто-детект

Параметры целевого репо: `PROJECT_NAME`, `REPO_PATH`, `DOC_ROOT`, `ARCHCORE_BIN`.
`bootstrap.sh` принимает их флагами; незаданные — вычисляются авто-детектом:

```text
PROJECT_NAME  <- dirname репо (fallback: имя git-remote)
DOC_ROOT      <- первый существующий из: docs/spec, .trae/specs, docs (иначе пусто)
ARCHCORE_BIN  <- command -v archcore (fail-first, если нет)
```

`DOC_ROOT` подставляется в шаблоны правил как «существующая каноническая документация
проекта». Если не найден — используется нейтральная формулировка без конкретного пути.

### D-k3. Механизм установки — три равнозначных входа

1. `bootstrap.sh` — идемпотентное применение контура к репо (основной механизм).
2. `PROMPT.md` — готовый промпт для нового чата («прочитай `<kit>/ONBOARDING.md` и …»).
3. TRAE-skill `ai-sdlc-bootstrap` — запуск по слэш-команде (opt-in установка в
   `~/.trae/skills/`).

### D-k4. Что bootstrap кладёт в целевой репо

```text
<repo>/.trae/rules/sdlc-core.md      (alwaysApply)  новый файл
<repo>/.trae/rules/sdlc-gates.md     (conditional)  новый файл
<repo>/.trae/mcp.json                merge/create сервера archcore (абсолютные пути)
<repo>/AGENTS.md                     managed-блок ai-sdlc-toolkit (create/merge)
<repo>/.trae/ai-sdlc/playbooks/*.md  копия polyglot-плейбуков
<repo>/.gitignore                    строка .sdlc-backup-*/
<repo>/.sdlc-backup-A/               бэкап затронутых файлов (состояние A)
```

### D-k5. Что bootstrap НЕ делает

- Не создаёт `.archcore/` — это отдельный шаг `archcore init`.
- Не трогает существующие `.trae/skills/`, `.trae/specs/`, `.trae/documents/`
  (в NeuroSoul они уже есть и содержат артефакты).
- Не ставит CI и branch protection — только шаблоны в `template/ci/` (opt-in `--with-ci`).
- Не делает `commit`, `push`, `merge`, PR, deploy.
- Не читает и не пишет секреты; MCP-конфиг содержит только env-ссылки.

### D-k6. Managed-блок AGENTS.md

Маркеры `<!-- ai-sdlc-toolkit:start -->` / `<!-- ai-sdlc-toolkit:end -->` — идемпотентная
замена содержимого между маркерами; при отсутствии — добавление в конец. Ручные правки
внутри блока перезаписываются (это заявлено в самом блоке).

### D-k7. Лёгкие always-apply правила, тяжёлое — отдельно

`sdlc-core.md` (alwaysApply) держим компактным: иерархия источников истины, mandatory
workflow, approval gates, secrets. Команды проверки по стекам выносятся в **playbooks**
(`template/playbooks/{python,node,ios,android,kotlin-jvm}.md`) и копируются в репо; gates —
в `sdlc-gates.md` (conditional).

### D-k8. Версионирование

Локальный `git init` в `ai-sdlc`, без remote и без push. Коммиты — только по явному
разрешению пользователя.

## Контракт bootstrap

```text
bootstrap.sh --repo <ABS> [--project-name NAME] [--doc-root PATH]
             [--dry-run] [--no-backup] [--with-ci]
exit 0  — применено (или dry-run показан)
exit 1  — fail-first: нет --repo / не git-репо / нет шаблона / нет archcore|jq|python3
invariant: повторный прогон без изменений источника не меняет дерево (идемпотентность)
test: dry-run на NeuroSoul печатает ожидаемый план; apply → git status показывает ровно
      ожидаемые файлы; второй прогон → "обновлено/без изменений", дерево стабильно
```

## Артефакты (deliverable)

```text
ai-sdlc/
├── README.md                 что это, быстрый старт, отношение к algoinsight-sdlc
├── METHODOLOGY.md            методичка AI-SDLC (RU, переносимая, фазы 0-3)
├── ONBOARDING.md             runbook агента: recon → params → apply → verify
├── PROMPT.md                 готовый промпт для нового чата
├── CHECKLIST.md              критерии приёмки установки на репо
├── DECISIONS.md              принятые решения ядра (baseline)
├── bootstrap.sh              идемпотентное применение (generic)
├── template/
│   ├── agents-sdlc-block.md
│   ├── rules/sdlc-core.md
│   ├── rules/sdlc-gates.md
│   ├── mcp.json.tmpl
│   ├── playbooks/{README,python,node,ios,android,kotlin-jvm}.md
│   ├── ci/{branch-protection.md,sdlc-gates.yml.tmpl}
│   └── skill/ai-sdlc-bootstrap/SKILL.md
└── docs/staging/specs/2026-10-19-ai-sdlc-toolkit.md   (этот файл)
```

## Вне скоупа (non-goals)

- Автоматическая установка Graphify (бинарник отсутствует в системе) — только инструкция.
- Миграция существующей документации проектов в `.archcore/`.
- Модификация `algoinsight-sdlc` и уже внедрённых контуров bricks/prediction/engine.
- Автоматический push, CI-настройка без флага, установка skill без подтверждения.

## Открытые вопросы

Нет. Развилки (основа ядра, git, состав) закрыты ответами пользователя 2026-10-19.
