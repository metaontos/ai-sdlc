# AI-SDLC portable kit — план

Дата: 2026-10-19
Спека: `docs/staging/specs/2026-10-19-ai-sdlc-toolkit.md`
Область: `/Users/aleksandrelizarov/Documents/ai-sdlc`

Каждая задача оставляет репозиторий в консистентном состоянии. Проверки — исполняемые
команды или явный manual-check. Применение к `NeuroSoul` в этой задаче **не выполняется**
(пользователь запустит его отдельно в новом чате); верификация идёт на временном репо.

## Задачи

- [x] T1: Скелет репозитория kit
  goal: создать структуру `ai-sdlc/`, `git init`, базовые `README.md`, `CHANGELOG.md`, `.gitignore`, `Makefile`-runner.
  files: `ai-sdlc/{README.md,CHANGELOG.md,.gitignore,Makefile}`
  acceptance: `git -C ai-sdlc rev-parse --is-inside-work-tree` = true; `make -n help` печатает цели; файлы существуют.
  spec: D-k8

- [x] T2: Шаблоны TRAE-правил и managed-блок
  goal: обобщённые `template/rules/sdlc-core.md` (alwaysApply), `template/rules/sdlc-gates.md` (conditional), `template/agents-sdlc-block.md` с маркерами.
  files: `template/rules/*.md`, `template/agents-sdlc-block.md`
  acceptance: frontmatter с `alwaysApply` корректен; placeholder `{{DOC_ROOT}}` присутствует в правилах; маркеры блока `ai-sdlc-toolkit:start/end` на месте.
  spec: D-k2, D-k6, D-k7

- [x] T3: Шаблон MCP-конфигурации
  goal: `template/mcp.json.tmpl` c плейсхолдерами `{{ARCHCORE_BIN}}`, `{{REPO_PATH}}`.
  files: `template/mcp.json.tmpl`
  acceptance: `jq -e '.mcpServers.archcore.args' <(sed 's|{{ARCHCORE_BIN}}|x|;s|{{REPO_PATH}}|/tmp|' template/mcp.json.tmpl)` не падает.
  spec: D-k3, D-k4

- [x] T4: `bootstrap.sh` — обобщённый, идемпотентный
  goal: применить контур к репо: флаги `--repo/--project-name/--doc-root/--dry-run/--no-backup/--with-ci`, авто-детект, бэкап A, merge MCP, managed-блок, копия playbooks, `.gitignore`.
  files: `bootstrap.sh`
  acceptance: прогон на временном git-репо → ожидаемые файлы; повторный прогон не меняет дерево; `--dry-run` ничего не пишет; без `--repo`/в не-git выходит с кодом 1 и понятным сообщением.
  spec: контракт bootstrap (D-k2, D-k4, D-k5)

- [x] T5: Polyglot-плейбуки
  goal: `template/playbooks/{README,python,node,ios,android,kotlin-jvm}.md` — команды test/lint/build/typecheck по стекам.
  files: `template/playbooks/*.md`
  acceptance: каждый playbook содержит ≥1 исполнимую команду на секцию; README ссылается на все пять.
  spec: D-k7

- [x] T6: CI / branch-protection шаблоны
  goal: `template/ci/branch-protection.md` и `template/ci/sdlc-gates.yml.tmpl` (workflow-gate).
  files: `template/ci/*`
  acceptance: YAML-шаблон валиден как структура GitHub Actions (`on`/`jobs` присутствуют); md описывает required checks.
  spec: D-k5

- [x] T7: TRAE-skill `ai-sdlc-bootstrap`
  goal: `template/skill/ai-sdlc-bootstrap/SKILL.md` — слэш-команда для применения kit.
  files: `template/skill/ai-sdlc-bootstrap/SKILL.md`
  acceptance: frontmatter `name`/`description` присутствует; тело ссылается на `ONBOARDING.md`; инструкция установки в `~/.trae/skills/` описана.
  spec: D-k3

- [x] T8: Методичка `METHODOLOGY.md`
  goal: переносимое RU-описание процесса: слои, workflow, gates, routing документов, фазы 0-3, опц. Graphify/Archify.
  files: `METHODOLOGY.md`
  acceptance: покрыты triage-таблица, mandatory workflow, approval gates, routing, фазы; нет `algoinsight`-специфики (MOEX/timeframes/три репо).
  spec: D-k1

- [x] T9: `PROMPT.md` и `ONBOARDING.md`
  goal: готовый промпт для нового чата + пошаговый runbook агента (preflight → recon → params → apply → `archcore init` → verify).
  files: `PROMPT.md`, `ONBOARDING.md`
  acceptance: PROMPT.md содержит абсолютный путь к `ONBOARDING.md` и слот для целевого репо; ONBOARDING описывает fail-first preflight и recon-выход (стек, DOC_ROOT, существующие `.trae/*`).
  spec: D-k2, D-k3

- [x] T10: `CHECKLIST.md` и `DECISIONS.md`
  goal: критерии приёмки установки на репо + baseline-решения ядра.
  files: `CHECKLIST.md`, `DECISIONS.md`
  acceptance: checklist покрывает установку, поведение (smoke), фазу 2; decisions фиксируют D-k1..D-k8.
  spec: Артефакты

- [x] T11: Верификация kit (dry-run + идемпотентность)
  goal: проверить bootstrap на временном репо и read-only dry-run против `NeuroSoul`.
  files: (без изменений в дереве kit, кроме исправлений по результатам)
  acceptance: на temp-репо apply → `git status` показывает ровно ожидаемые файлы; второй apply идемпотентен; dry-run против `NeuroSoul` печатает план и **не** меняет `git status` в NeuroSoul.
  spec: `test:` из спеки

## Открытые вопросы

Нет.
