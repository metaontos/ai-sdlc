[English](README.md) | **Русский**

# Хосты агентов (agent host adapter)

Контур AI-SDLC **агент-агностичен**: методология описывает *что* требуется от среды, а хост
реализует это своими средствами. Этот каталог — слой адаптеров: он переводит один канонический
контур в раскладку конкретного хоста.

`bootstrap.sh --host <NAME>` выбирает адаптер (`trae` по умолчанию). Каноническое содержимое
(правила, плейбуки, персоны, skill, spec-package, контракты, контекст, метрики, tools) одно и то
же; различается лишь **куда** оно кладётся и **как** объявляется MCP.

В исходном kit здесь лежат адаптеры и реестр. В целевой репозиторий bootstrap копирует
этот README и снимок `hosts.conf`; исходные `host.conf` и MCP-шаблоны туда не копируются.
Добавление/изменение адаптера выполняется только в исходном kit, затем повторяется apply.

## Контракт хоста

Хост поддерживает SDD, если умеет шесть вещей (степень обязательности — в скобках):

| # | Возможность | Назначение в SDD | Обязательность |
|---|---|---|---|
| 1 | Постоянные инструкции | язык, иерархия источников истины, границы полномочий | обязательна |
| 2 | Переиспользуемые процедуры | спецификация, дизайн, план, реализация, ревью, релиз | обязательна |
| 3 | Инструменты (MCP/tool) | доступ к каноническим документам и структуре кода | обязательна |
| 4 | Изолированные субагенты | независимое ревью с нулевым контекстом (рой) | нужна для design gate |
| 5 | Хуки/автоматизация | принуждение инвариантов вне промпта | опциональна |
| 6 | Внешний CI/CD | жёсткие проверки, branch protection, approvals | обязательна |

## Интерфейс адаптера

Адаптер — каталог `template/hosts/<NAME>/` с файлом `host.conf` (строки `KEY=VALUE`):

```text
HOST_NAME            имя хоста (= имя каталога)
HOST_GRAPHIFY_PLATFORM платформа Graphify; обязательна для RUN_GRAPHIFY_INSTALL=1
HOST_STATUS          reference | verify          — «эталон» или «сверить с докой хоста»
HOST_NEUTRAL_ROOT    куда класть каноническое содержимое (.trae/ai-sdlc | .ai-sdlc)
HOST_RULES_DIR       каталог файлов правил (.trae/rules | .ai-sdlc/rules)
HOST_SKILLS_DIR      каталог процедур/skill (.trae/skills | .agents/skills | …)
HOST_AGENTS_FILE     корневой файл инструкций (AGENTS.md | CLAUDE.md | GEMINI.md)
HOST_RULE_FRONTMATTER trae | claude | none        — формат YAML-шапки файлов правил
HOST_DOC_ROOT_CANDIDATES кандидаты авто-детекта DOC_ROOT (напр. «docs/spec docs»)
HOST_MCP_PATH        путь MCP-конфига в целевом репозитории
HOST_MCP_TEMPLATE    шаблон MCP-конфига (путь относительно template/, обычно hosts/<NAME>/…)
HOST_MCP_MODE        merge-json | write-file | merge-toml | none
HOST_MCP_JSON_KEY    (merge-json) ключ-контейнер серверов: mcpServers | mcp
HOST_MCP_JSON_UNION  (merge-json, опц.) ключи-списки для объединения: instructions
HOST_TRIAGE_SKILL    имя процедуры triage (первый шаг Mandatory workflow); none = встроенная
HOST_REVIEW_SKILL    имя post-code review процедуры (Gate 5); none = встроенная
HOST_SUBAGENTS       yes | no | verify
HOST_HOOKS           <фаза/механизм>
```

`HOST_TRIAGE_SKILL`/`HOST_REVIEW_SKILL` — это **процессные точки привязки**: имя процедуры,
которую агент загружает на соответствующем шаге. Значение подставляется в правила токенами
`{{TRIAGE_SKILL}}`/`{{REVIEW_SKILL}}`; при `none` действует встроенная процедура правил
(Mandatory workflow в `sdlc-core.md` / review gate в `sdlc-gates.md`). Ядро не содержит
host-специфичных имён процедур.

`HOST_RULE_FRONTMATTER` задаёт, как слой адаптера нормализует YAML-шапку файлов правил:
`trae` — оставить как есть (`alwaysApply`/`globs`); `claude` — `globs` → `paths`,
`alwaysApply` убрать; `none` — шапку убрать (плоский Markdown). Ядро правил хранит
TRAE-совместимую шапку, а хост-нейтральные хосты её отбрасывают.

`HOST_MCP_MODE=merge-toml` вкладывает фрагмент MCP между managed-маркерами-комментариями
(`# ai-sdlc-toolkit:start` / `# ai-sdlc-toolkit:end`) в проектном TOML-конфиге хоста
(напр. `.codex/config.toml`), сохраняя пользовательскую часть файла.

Правила вынесены в **общий** источник: они одинаковы для всех хостов, а слой адаптера задаёт
каталог. Поэтому `sdlc-core.md`/`sdlc-gates.md` не зависят от хоста.

## Реестр

Полный список — в [hosts.conf](hosts.conf)
(`HOSTS="trae codex opencode pi claude gemini generic"`). Неизвестный хост — **fail-first**
(до записи в целевой репозиторий).

## Соответствие хостов

Ячейки — ориентир. Для хостов со статусом `verify` конкретные пути/форматы **сверяются с
документацией хоста** перед внедрением.

| Возможность | TRAE (reference) | Codex | opencode | pi agent | Claude Code | Gemini CLI | generic |
|---|---|---|---|---|---|---|---|
| Постоянные инструкции | `.trae/rules/*.md` (`alwaysApply`/`globs`) | `AGENTS.md` + `.ai-sdlc/rules/*.md` | `AGENTS.md` + `instructions` | `AGENTS.md` | `CLAUDE.md` + `.claude/rules/*.md` (`paths`) | `GEMINI.md` + `.ai-sdlc/rules/*.md` | `AGENTS.md` + `.ai-sdlc/rules/*.md` |
| Процедуры | `.trae/skills/<name>/SKILL.md` | `.agents/skills/` | `.opencode/skills/` | `.pi/skills/` | `.claude/skills/` | `.gemini/skills/` | `.agents/skills/` |
| Инструменты / MCP | `.trae/mcp.json` (`mcpServers`) | `.codex/config.toml` — фрагмент | `opencode.json` (`mcp`) | нет (сверить) | `.mcp.json` (`mcpServers`) | `.gemini/settings.json` (`mcpServers`) | нет (сверить) |
| Изолированные субагенты | инструмент запуска субагентов (Task) | сверить | сверить | сверить | есть | сверить | сверить |
| Хуки | Фаза 3 | сверить | плагины (сверить) | сверить | сверить | сверить | сверить |
| CI/CD | GitHub Actions | GitHub Actions | GitHub Actions | GitHub Actions | GitHub Actions | GitHub Actions | GitHub Actions |

## Внешние опциональные слои

Часть возможностей закрывается внешними инструментами, которые ставятся **отдельно** и лежат
**вне инвариантов ядра** (zero-dependency, read-only, host-agnostic, идемпотентность). Они не
являются источником истины контура и в `bootstrap.sh` не входят; из ядра только Graphify
подключается профилем (`RUN_GRAPHIFY_INSTALL=1` + `HOST_GRAPHIFY_PLATFORM`), и то с
footprint-guard против неидемпотентности.

- **Graphify** — структурная карта кода (`graphify-out/graph.json`); ставится профилем и
  упоминается в правилах.
- **Hindsight** (`hindsight.ai/oss`) — долговременная память агента (`retain`/`recall`/
  `reflect`) поверх Postgres+pgvector. Ставится своей командой
  `npx @vectorize-io/hindsight-coding-agents install <harness>` и пишет **пользовательские**
  конфиги агента (хуки + MCP-сервер `hindsight` + skill), а не `<NEUTRAL_ROOT>` репозитория.
  Поэтому в kit он **не встраивается**: требует сервера/сети, пишет в `~/` и имеет собственный
  autoUpdate — это противоречит инвариантам ядра. Трактуй его как опциональный индекс поверх
  git-истории, который **не заменяет** канонический источник истины (`<NEUTRAL_ROOT>`,
  `DECISIONS.md`, спеки `.archcore`).
- **UI UX Pro Max** (`uupm.cc`, MIT) — AI-скилл «дизайн-интеллект» (UI-стили, палитры,
  шрифты, UX-правила, генератор дизайн-систем). Ставится отдельно
  (`npm i -g ui-ux-pro-max-cli` → `uipro init --ai <agent>`) и раскладывает свой скилл в
  `<SKILLS_DIR>`; поисковая часть — python stdlib **без сети**, но сам инсталлятор — npm, а
  `--global` пишет в `~/`. В kit **не встраивается** (npm-зависимость, записи вне
  нейтрального корня, крупный payload). Роль — компаньон к web-плейбуку: визуальная система,
  тогда как плейбук отвечает за веб-стандарты. Помех `toolkit-drift`/`debt-ratchet`/
  `docs-lint` не создаёт: чужой подкаталог скилла вне манифеста, а dot-каталоги и
  не-исходники инструменты пропускают.

## Как добавить хост в исходном kit

Пути в шагах ниже относятся к клону `ai-sdlc`, а не к установленному контуру:

1. Скопируй `template/hosts/generic/` (хост-нейтральная заготовка) или `template/hosts/pi/`.
2. Заполни `host.conf` (эталон — `template/hosts/trae/host.conf`).
3. Если MCP объявляется файлом — положи шаблон **внутрь каталога хоста** и укажи его в
   `HOST_MCP_TEMPLATE` (путь относительно `template/`, напр. `hosts/trae/mcp.json.tmpl`),
   задай `HOST_MCP_MODE` (`merge-json` | `write-file` | `merge-toml` | `none`). Отсутствие
   шаблона при `HOST_MCP_MODE != none` — fail-first.
4. Добавь имя в `hosts.conf`.
5. Пометь `HOST_STATUS=verify`, пока раскладка не проверена на живом хосте.
6. Если профиль запрашивает Graphify, укажи поддерживаемую `HOST_GRAPHIFY_PLATFORM`
   и проверь, что `--project` устанавливает конфигурацию именно выбранного хоста.
7. Регенерируй golden-фикстуры и проверь дифф:
   `AI_SDLC_UPDATE_FIXTURES=1 python3 -m unittest discover -s tests -p 'test_round15_*.py'`,
   затем `git diff tests/fixtures/` — должны измениться только ожидаемые раскладки.
   Без регенерации `make test` падает: `test_fixture_contains_every_registry_host` требует
   совпадения состава хостов в фикстуре и реестре.
