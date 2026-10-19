# Решения (baseline ядра ai-sdlc)

Дата: 2026-10-19.
Область: `/Users/aleksandrelizarov/Documents/ai-sdlc`.
Источник: `docs/staging/specs/2026-10-19-ai-sdlc-toolkit.md`.

## D-k1. Позиционирование ядра

`ai-sdlc` — **универсальное ядро** шаблонов процесса. `algoinsight-sdlc` остаётся рабочим
частным случаем и **не модифицируется**. Универсальные части выносятся и переобобщаются;
`algoinsight`-специфика (MOEX timeframes, record-модели, «три репо») в ядро **не переносится**.

**Альтернативы:** заменить `algoinsight-sdlc`; сделать обёртку поверх него.
Отклонены: сломали бы уже внедрённый контур bricks/prediction/engine.

## D-k2. Проект-агностичность через параметры + авто-детект

Параметры целевого репо: `PROJECT_NAME`, `REPO_PATH`, `DOC_ROOT`, `ARCHCORE_BIN`.
`bootstrap.sh` принимает их флагами; незаданные вычисляются авто-детектом:

```text
PROJECT_NAME  <- basename репо (fallback: имя git-remote)
DOC_ROOT      <- первый существующий из: docs/spec, .trae/specs, docs (иначе пусто)
ARCHCORE_BIN  <- command -v archcore (fail-first, если нет)
```

`DOC_ROOT` подставляется в шаблоны правил как «существующая каноническая документация
проекта». Если не найден — нейтральная формулировка без конкретного пути.

## D-k3. Механизм установки — три равнозначных входа

1. `bootstrap.sh` — идемпотентное применение контура (основной механизм).
2. `PROMPT.md` — готовый промпт для нового чата.
3. TRAE-skill `ai-sdlc-bootstrap` — запуск по слэш-команде (opt-in в `~/.trae/skills/`).

## D-k4. Что bootstrap кладёт в целевой репо

```text
<repo>/.trae/rules/sdlc-core.md      (alwaysApply)  новый файл
<repo>/.trae/rules/sdlc-gates.md     (conditional)  новый файл
<repo>/.trae/mcp.json                merge/create сервера archcore (абсолютные пути)
<repo>/AGENTS.md                     managed-блок ai-sdlc-toolkit (create/merge)
<repo>/.trae/ai-sdlc/playbooks/*.md  копия polyglot-плейбуков
<repo>/.gitignore                    строка .sdlc-backup-*/
<repo>/.sdlc-backup-A/               бэкап затронутых файлов (состояние A)
```

## D-k5. Что bootstrap НЕ делает

- Не создаёт `.archcore/` — это отдельный шаг `archcore init`.
- Не трогает существующие `.trae/skills/`, `.trae/specs/`, `.trae/documents/`.
- Не ставит CI и branch protection — только шаблоны в `template/ci/` (opt-in `--with-ci`).
- Не делает `commit`, `push`, `merge`, PR, deploy.
- Не читает и не пишет секреты; MCP-конфиг содержит только env-ссылки и абсолютные пути.

## D-k6. Managed-блок AGENTS.md

Маркеры `<!-- ai-sdlc-toolkit:start -->` / `<!-- ai-sdlc-toolkit:end -->` — идемпотентная
замена содержимого между маркерами; при отсутствии — добавление в конец. Ручные правки
внутри блока перезаписываются (это заявлено в самом блоке).

## D-k7. Лёгкие always-apply правила, тяжёлое — отдельно

`sdlc-core.md` (alwaysApply) держим компактным: иерархия источников истины, mandatory
workflow, approval gates, secrets. Команды проверки по стекам выносятся в **playbooks**
(`template/playbooks/{python,node,ios,android,kotlin-jvm}.md`) и копируются в репо; gates —
в `sdlc-gates.md` (conditional).

## D-k8. Версионирование

Локальный `git init` в `ai-sdlc`, без remote и без push. Коммиты — только по явному
разрешению пользователя.

## Инвариант ядра

**Идемпотентность:** повторный прогон `bootstrap.sh` без изменений источника не меняет
дерево целевого репозитория. Обе ветки работы с `.trae/mcp.json` (create и merge) приводят
JSON к единому формату (`json.loads` → `json.dumps(indent=2)`), иначе первый и второй
прогон давали бы разный вид файла.
