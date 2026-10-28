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

> **Обновлено D-k10 (2026-10-28).** Разделение «ядро vs частный случай» признано дрейфом:
> частный случай консолидирован в ядро как профиль `algoinsight`. См. D-k10/D-k11.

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
<repo>/.trae/rules/sdlc-core.md        (alwaysApply)  новый файл
<repo>/.trae/rules/sdlc-gates.md       (conditional)  новый файл
<repo>/.trae/mcp.json                  merge/create сервера archcore (абсолютные пути)
<repo>/AGENTS.md                       managed-блок ai-sdlc-toolkit (create/merge)
<repo>/.trae/ai-sdlc/playbooks/*.md    копия polyglot-плейбуков
<repo>/.trae/ai-sdlc/agents/egm-*.md   персоны Goldfish-ревью (read-only)
<repo>/.trae/skills/egm-review/SKILL.md  skill Goldfish-ревью
<repo>/.gitignore                      строка .sdlc-backup-*/
<repo>/.sdlc-backup-A/                 бэкап затронутых файлов (состояние A)
```

С `--profile NAME` поверх базовых правил накладываются переопределения профиля
(`template/profiles/<NAME>/rules/*.md`) и применяются его настройки (см. D-k11).

## D-k5. Что bootstrap НЕ делает

- Не создаёт `.archcore/` — это отдельный шаг `archcore init`.
- Не трогает существующие `.trae/skills/` (кроме добавления собственного `egm-review/`),
  `.trae/specs/`, `.trae/documents/`.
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

Репозиторий `ai-sdlc` версионируется в приватном GitHub-remote `metaontos/ai-sdlc`.
Коммиты и push — только по явному разрешению пользователя.

## D-k9. Goldfish-слой (design gate) — порт уникальной части EGM

Внедряется только **уникальный** слой Elephant-Goldfish Model (Google): пре-код дизайн-ревью
спецификации роем read-only субагентов-персон. Полный EGM **не** портируется — `brainstorm`/
`draft` пересекаются с Praxis `design`/`plan` и Graphify, а `plugin install` не поддерживает TRAE.

Состав: skill `egm-review` (`.trae/skills/egm-review/SKILL.md`) + четыре персоны
(`.trae/ai-sdlc/agents/egm-{zoom-out,comprehension,critic,readiness}.md`). Gate встроен в
`sdlc-gates.md` (design gate, перед plan gate) и в mandatory workflow.

**Техническое ограничение:** субагенты TRAE не имеют доступа к Archcore MCP. Поэтому они
читают raw-файл спеки `.archcore/**` **read-only** — это единственное ослабление правила
«только MCP»; **пишет** отчёт в `.archcore/` только агент-Elephant через MCP `create_document`.

**Границы:** `egm-review` — пре-код (спека); `praxis-review` — пост-код (перед merge).

**Failure behavior:** нет инструмента субагентов — стоп (ревью не подменяется рассуждением
в общем контексте); нет файла спеки — стоп; нет персон — стоп.

## D-k10. Консолидация: единственный kit `ai-sdlc`

`algoinsight-sdlc` **выводится из эксплуатации**: его содержимое на ~85% совпадало с ядром
(одна модель, те же цели установки, тот же `sdlc-gates.md`; `project-rules.md` отличался
только строкой locus/глоссария). Единственный владелец шаблонов — `ai-sdlc`.

Это **заменяет** D-k1 в части «`algoinsight-sdlc` не модифицируется»: частный случай
переносится в ядро профилем (D-k11). Репозиторий `algoinsight-sdlc` удаляется после
верификации раскатки по трём algoinsight-репо.

**Выполнено (2026-10-28):** уникальные артефакты (`docs/staging/specs|plans/2026-10-19-phase2-graphify-archify-ci.md`)
перенесены в этот репозиторий; локальный клон `algoinsight-sdlc` удалён. Полный бэкап
всех ссылок (включая orphan-ветку `chore/ai-sdlc-phase2`) — `~/Documents/algoinsight-sdlc-final.bundle`.
**Архивировано (2026-10-28):** GitHub-remote `TheALGOinsight/algoinsight-sdlc` переведён в
read-only (archived); действующий дом кита — приватный `metaontos/ai-sdlc`.

**Альтернатива:** держать два kit — отклонена: неизбежный дрейф шаблонов и правил.

## D-k11. Профиль `algoinsight` вместо второго kit

Специфика семейства algoinsight выражается профилем `template/profiles/algoinsight/`,
который активируется флагом `bootstrap.sh --profile algoinsight`:

- `profile.conf` — настройки: `DOC_ROOT_DEFAULT=docs`, `RUN_GRAPHIFY_INSTALL=1`;
- `rules/sdlc-core.md` — переопределение правил (locus `docs/README.md → docs/spec/<slug>/`,
  `docs/glossary.md`, формулировка «несколько репозиториев»).

Базовое ядро остаётся проект-агностичным; профиль лишь накладывается поверх. Неизвестный
профиль — **fail-first** без записи в целевой репозиторий.

## D-k12. Порт решений algoinsight в ядро

Из `algoinsight-sdlc` в ядро переносятся как знания профиля:

- **Archify pin v3.2.0** и `ARCHIFY_UPDATE_CHECK_DISABLED=1` — версия фиксируется релизом
  skill'а (глобально), апдейт-чек отключён, чтобы версия не дрейфовала.
- **CI без enforcement на GitHub Free** — для приватных репо Free недоступны ни
  branch protection, ни rulesets (`403`); `test` остаётся обязательным check'ом по конвенции.
- **Герметичный subset на required-check** (prediction) — полный сьют не герметичен на
  чистом раннере; исключения перечисляются с причиной в workflow, долг — в плане.

## D-k13. Раскатка и унификация имени правил

Во всех целевых репозиториях имя always-apply правила унифицируется:
`project-rules.md` → `sdlc-core.md`. `algoinsight-prediction` — восстановление неполного
контура (`.trae/rules/`, `.trae/mcp.json`). `algoinsight-sdlc` выведен из эксплуатации (архивирован).

## Инвариант ядра

**Идемпотентность:** повторный прогон `bootstrap.sh` без изменений источника не меняет
дерево целевого репозитория. Обе ветки работы с `.trae/mcp.json` (create и merge) приводят
JSON к единому формату (`json.loads` → `json.dumps(indent=2)`), иначе первый и второй
прогон давали бы разный вид файла.
