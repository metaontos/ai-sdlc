# Фаза 2 — Graphify, Archify, CI и branch protection

Дата: 2026-10-19
Статус: accepted (утверждено пользователем 2026-10-20)
Область: `algoinsight-bricks`, `algoinsight-prediction`, `algoinsight-engine` (пери-репо)
и `algoinsight-sdlc` (общий кита процесса)

## Цель

Раскатать Фазу 2 AI-SDLC в трёх репозиториях: структурная карта кода (Graphify),
глобальная визуализация (Archify), CI-гейт и branch protection (solo-профиль).

## Контекст (recon)

- Фаза 1 выполнена **только в bricks**: есть `.trae/mcp.json` (archcore), `.trae/rules/*`
  и managed-блок `ai-sdlc-toolkit` в `AGENTS.md`.
- **prediction**: `.trae/` есть (`documents/`, `specs/` — отслеживаются git), но нет
  `.trae/mcp.json`, `.trae/rules/*`, managed-блока. `.github/workflows` нет.
- **engine**: `.trae/` отсутствует, managed-блока нет, `.github/workflows` нет.
- `graphify` уже установлен глобально: `graphifyy 0.9.92` (+ `graphify-mcp`) через `uv tool`,
  бинарь `~/.local/bin/graphify`; `graphify-out/` нигде не собран.
- `archify` уже установлен глобально: `~/.trae/skills/archify` → `~/.agents/skills/archify`
  (v3.2.0, источник `https://github.com/tt-a1i/archify`).
- Branch protection на `main` не включена ни в одном из трёх репо (HTTP 404).
- `gh` авторизован (`metaontos`, scopes: `repo`, `workflow`, `read:org`, `gist`).

## Решения

### D-p1. Область и предусловие Фазы 1

Пери-репо Фаза 2 выполняется в **bricks + prediction + engine**. Поскольку prediction и
engine не имеют Фазы 1, в рамках этой же задачи сначала раскатывается Фаза 1:
`algoinsight-sdlc/bootstrap.sh --repo <repo>` + `archcore init`.

### D-p2. Graphify — пери-репо

В каждом репо:

```text
graphify install --platform trae --project   # .trae/skills/graphify/ + секция ## graphify в AGENTS.md
graphify extract . --code-only               # graphify-out/{graph.json,GRAPH_REPORT.md,...}
```

Инструмент глобальный (уже установлен) — не дублируется по репо.

### D-p3. Graphify MCP

Сервер `graphify` (`graphify-mcp`, stdio) добавляется в `.trae/mcp.json` каждого репо
рядом с `archcore`, по образцу merge-логики `bootstrap.sh`.

### D-p4. `.trae/` не версионируется

`.trae/` — локальный процесс-конфиг; `.trae/mcp.json` содержит машинно-специфичные
абсолютные пути и не должен попадать в git.

- **bricks**: `.trae/` уже в `.gitignore` — без изменений.
- **engine**: добавить `.trae/` в `.gitignore`.
- **prediction**: добавить узкие записи `.trae/mcp.json`, `.trae/rules/`, `.trae/skills/`;
  уже отслеживаемые `.trae/specs/`, `.trae/documents/` не трогать.

Следствие: шаблоны процесса остаются единственным владением `algoinsight-sdlc`;
в репозиторий коммитится только секция `## graphify` внутри `AGENTS.md`.

### D-p5. `graphify-out/` не версионируется

`graphify-out/` — derived-артефакт, пересобирается бесплатно (`graphify update .`,
AST-only, без API-вызовов). Добавляется в `.gitignore` всех трёх репо: избегаем
много-МБ диffов в каждом PR. *(Решение можно перевернуть на «коммитить» при утверждении.)*

### D-p6. Archify — глобально и один раз

Установка глобальная (не дублируется в трёх репо): `~/.trae/skills/archify` →
`~/.agents/skills/archify`, версия **3.2.0**. Пин версии — `ARCHIFY_UPDATE_CHECK_DISABLED=1`
в `~/.zshrc` (глобальная среда). Установленный источник и версия фиксируются в `DECISIONS.md`.

```text
resolved (2026-10-20): копия исходников по git SHA не делается; пин = релиз 3.2.0
          (источник https://github.com/tt-a1i/archify) + ARCHIFY_UPDATE_CHECK_DISABLED=1.
```

### D-p7. CI

Доступ к приватным репозиториям из CI: fine-grained PAT (read-only Contents на
`algoinsight-bricks`, `algoinsight-prediction`, `algoinsight-core`) хранится секретом
`ALGOINSIGHT_READ_PAT` в `algoinsight-prediction` и `algoinsight-engine`. Токен задаёт
пользователь (`gh secret set` или UI); в чат он не передаётся. Авторизация git-fetch —
через credential helper по официальной рекомендации uv:
`echo "${{ secrets.ALGOINSIGHT_READ_PAT }}" | gh auth login --with-token && gh auth setup-git`.

Recon: prediction тянет bricks как **editable path** `../algoinsight-bricks`
(`[tool.uv.sources]`); engine тянет `algoinsight-bricks` **и** `algoinsight-prediction`
(`integration-prediction` → `moex-prediction`) как git-зависимости. Оба репо приватны.

- **bricks**: существующий `.github/workflows/ci.yml` (job `test`) — без изменений
  (self-contained, токен не нужен).
- **prediction**: новый `.github/workflows/ci.yml`:
  `checkout` prediction в подкаталог `prediction` (`path: prediction`);
  `checkout` bricks в соседний `algoinsight-bricks` (`path: algoinsight-bricks`,
  `token: ${{ secrets.ALGOINSIGHT_READ_PAT }}`) — путь `../algoinsight-bricks` из
  `[tool.uv.sources]` резолвится относительно `prediction/`;
  затем (working-directory `prediction`) `uv sync --locked --group dev` →
  `uv run ruff check .` → `uv run pytest`. Optional-профили (`news`, `models`,
  `algosignals`) в гейт не входят: соответствующие тесты используют `pytest.importorskip`.
- **engine**: новый `.github/workflows/ci.yml`:
  `gh auth login --with-token` + `gh auth setup-git` с `ALGOINSIGHT_READ_PAT`
  (авторизация git-fetch для приватных git-зависимостей) → `uv sync --all-packages
  --all-extras --group dev --frozen` → `uv run pytest`.

Имя job во всех трёх — `test` (единый required check).

### D-p8. Branch protection (solo-профиль)

На `main` в трёх репо через `gh api PUT /repos/TheALGOinsight/algoinsight-<r>/branches/main/protection`:

```text
required_status_checks:        strict=true, contexts=["test"]
enforce_admins:                false
required_pull_request_reviews: required_approving_review_count=0   # PR обязателен, approvals=0
restrictions:                  null
allow_force_pushes:            false
allow_deletions:               false
```

Требуется admin на репозитории; при отказе (403/404) — fail-first и отчёт.

### D-p9. Тестовый PR как доказательство

Каждая правка Фазы 2 в репо заходит веткой + PR: CI должен стать зелёным, затем merge.
Это и есть исполняемая проверка DoD.

### D-p10. Распространение секции `## graphify`

Секцию `## graphify` владеет `graphify install`: он идемпотентно заменяет её на месте
(от заголовка `## graphify` до следующего H2 или EOF) и дописывает в конец `AGENTS.md`.
Текст секции в шаблон **не копируется** (копия заведомо устаревает и мешает
обновлению), а `bootstrap.sh` вызывает `graphify install --platform trae --project` в
целевом репо, если бинарь есть в PATH.

```text
resolved (2026-10-20): отвергнут вариант с вставкой секции внутрь managed-блока
          `ai-sdlc-toolkit`: замена секции graphify идёт до следующего `## `-заголовка,
          а внутри блока после `## graphify` его нет — замена затронула бы
          `<!-- ai-sdlc-toolkit:end -->` и сломала бы следующий bootstrap.
```

Требование: повторный запуск (bootstrap + graphify install) не дублирует секцию и не
меняет `AGENTS.md` — проверено на `algoinsight-bricks` (`shasum` до/после совпадает,
`grep -c '^## graphify$'` = 1).

## Контракт

```text
bootstrap (Фаза 1, prediction/engine):
  algoinsight-sdlc/bootstrap.sh --repo <ABS> [--dry-run]  → exit 0 | 1 (fail-first)
  archcore init                                            → создаёт .archcore/

graphify (пери-репо, из корня репо):
  graphify install --platform trae --project
  graphify extract . --code-only
  graphify query "<q>" | graphify path "<A>" "<B>" | graphify explain "<X>"   → exit 0

archify (глобально):
  node ~/.agents/skills/archify/bin/archify.mjs doctor      → без ошибок

branch protection:
  gh api PUT .../branches/main/protection  → 200

invariant: после включения protection прямой push в main отклоняется; все изменения — через PR.
```

## Failure modes

- Нет прав admin на репо → branch protection не ставится (сообщить, не подменять настройки).
- Нет секрета `ALGOINSIGHT_READ_PAT` → CI prediction/engine падает на checkout/fetch
  приватных зависимостей (fail-first, без fallback на публичный источник).
- engine CI требует network (git-зависимости bricks) → при недоступности CI красный.
- prediction CI синхронизирует только base + dev-группу; если тестам нужны extras
  (`algosignals`, `models`), добавить соответствующий `--extra` по факту красного PR.
- prediction/engine сейчас на feature-ветках (`chore/docs-add-dt010-archify-task-tracked`,
  `fix/tinvest-provider-clock-skew`) → перед apply перейти на `main`.
- `archcore init` в репо с существующей `docs/` структурой — проверить, что не затирает `docs/`.

## Test (исполняемая проверка DoD)

- `graphify query "<question>"` возвращает exit 0 в каждом из трёх репо.
- `node ~/.agents/skills/archify/bin/archify.mjs doctor` — без ошибок.
- `gh api .../branches/main/protection` возвращает профиль D-p8 в каждом репо.
- На тестовом PR required check `test` = `success` в каждом репо.

## Non-goals

- Фаза 3: TRAE hooks, multi-module topology, semantic pass Graphify, Sentry.
- Merged cross-repo граф (`graphify merge-graphs`).
- Миграция существующей документации в `.archcore/`.
- ADR границы Archcore↔locus для prediction/engine — требует MCP, привязанного к
  соответствующему репо (отдельный шаг после подключения MCP в сессии того репо).

## Working notes

- `graphify extract` принимает `--code-only` (AST-only, без LLM) → дешёвая и детерминированная сборка.
- `graphify install --platform trae --project` пишет `.trae/skills/graphify/` и секцию
  `## graphify` в `AGENTS.md`; текст секции советует коммитить `graphify-out/` — D-p5
  сознательно отклоняет это ради чистых PR (derived-артефакт).
- prediction: `make verify` = architecture + test + lint + notebook-check; CI берём минимальный (test + ruff).
- engine: Makefile отсутствует; команды берём из README/pyproject (`uv sync --all-packages
  --all-extras --group dev --frozen`, `uv run pytest`).
