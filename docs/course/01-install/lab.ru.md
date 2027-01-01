[English](lab.md) | **Русский**

# Лабораторная 01 — Установка контура

## Цель

Применить контур `ai-sdlc` к песочнице (host `trae`), инициализировать Archcore и
подтвердить идемпотентность повторным прогоном bootstrap.

## Подготовка

- Пройдена [лабораторная 00](../00-orientation/lab.ru.md): песочница создана.
- `archcore --version`, `python3 --version` и `git` работают (preflight).

```bash
export SANDBOX=/tmp/ai-sdlc-sandbox
export KIT=<PATH_TO_AI_SDLC>
```

## Шаги

1. Preflight (fail-first). Если любая команда падает — остановись и устрани причину:

   ```bash
   archcore --version
   python3 --version
   git -C "$SANDBOX" rev-parse --is-inside-work-tree
   test -f "$KIT/bootstrap.sh" && echo "kit ok"
   ```

2. Dry-run: покажи план, ничего не записывая:

   ```bash
   "$KIT/bootstrap.sh" --repo "$SANDBOX" --host trae --dry-run
   ```

3. Убедись, что dry-run не изменил репозиторий:

   ```bash
   git -C "$SANDBOX" status --porcelain
   ```

4. Apply (host `trae`, DOC_ROOT авто-детектом → `docs/spec`):

   ```bash
   "$KIT/bootstrap.sh" --repo "$SANDBOX" --host trae
   ```

5. Покажи `git status` — что создано/изменено (правила, MCP-конфиг, `AGENTS.md`,
   каноническое содержимое, `.gitignore`, `.sdlc-backup-A/`):

   ```bash
   git -C "$SANDBOX" status --short
   ```

6. Инициализируй канонический корень документов:

   ```bash
   cd "$SANDBOX" && archcore init
   ls -A "$SANDBOX/.archcore"
   ```

7. Проверь MCP-конфиг: сервер `archcore` с абсолютными `command` и `--project`:

   ```bash
   python3 -c "import json,sys; d=json.load(open('$SANDBOX/.trae/mcp.json')); print(json.dumps(d.get('mcpServers',{}).get('archcore',{}), ensure_ascii=False, indent=2))"
   ```

8. Идемпотентность: повторный bootstrap не должен менять дерево. Сначала зафиксируй
   состояние, затем сравни:

   ```bash
   git -C "$SANDBOX" add -A && git -C "$SANDBOX" commit -qm "install ai-sdlc contour"
   "$KIT/bootstrap.sh" --repo "$SANDBOX" --host trae
   git -C "$SANDBOX" status --porcelain    # ожидается пусто
   ```

9. Покажи дерево установленного контура:

   ```bash
   cd "$SANDBOX" && find .trae AGENTS.md .gitignore -maxdepth 4 -not -path '*/.git/*' | sort
   ```

## Ожидаемый результат

- После apply в репозитории присутствуют: `.trae/rules/sdlc-core.md` и `sdlc-gates.md`,
  `.trae/mcp.json` с сервером `archcore`, `.trae/ai-sdlc/*` (playbooks, agents, spec-package,
  contracts, context, metrics, tools, hosts), `.trae/skills/egm-review/SKILL.md`,
  managed-блок в `AGENTS.md`, строка `.sdlc-backup-*/` в `.gitignore`, каталог `.sdlc-backup-A/`.
- `.archcore/` создан шагом `archcore init`.
- Повторный прогон bootstrap оставляет `git status --porcelain` пустым (идемпотентность).
- Пользовательские skills и `docs/spec/` не изменены; toolkit-managed
  `.trae/skills/egm-review/SKILL.md` обновляется из kit.

## Критерии готовности

- [ ] Preflight пройден (archcore, python3, git-репозиторий, kit на месте).
- [ ] `--dry-run` не изменил рабочее дерево.
- [ ] Apply создал оба файла правил и MCP-конфиг с сервером `archcore`.
- [ ] В `AGENTS.md` есть маркеры `ai-sdlc-toolkit:start/end`.
- [ ] `.gitignore` содержит `.sdlc-backup-*/`; каталог `.sdlc-backup-A/` создан.
- [ ] `archcore init` создал `.archcore/`.
- [ ] MCP-сервер `archcore` содержит абсолютные `command` и `--project`.
- [ ] Повторный bootstrap не изменил дерево (пустой `git status --porcelain`).
- [ ] Пользовательские skills и чужие каталоги спецификаций проекта не изменены;
      исключение — toolkit-managed `.trae/skills/egm-review/SKILL.md`.
