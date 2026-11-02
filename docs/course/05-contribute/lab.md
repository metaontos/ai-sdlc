# Модуль 05 — лабораторная: новый хост-адаптер и профиль

## Цель

Добавить в kit новый хост-адаптер (например `mytool`) и профиль, раскатать контур в песочницу
в режиме предпросмотра, убедиться, что раскладка корректна, а неизвестный хост падает fail-first.

## Подготовка

- Kit = `/Users/aleksandrelizarov/Documents/ai-sdlc`.
- Песочница `$SANDBOX` = `/tmp/ai-sdlc-sandbox` — git-репозиторий.
- В `PATH`: `bash`, `git`, `python3`, `grep`, `sed`, `archcore`.

```bash
export KIT=/Users/aleksandrelizarov/Documents/ai-sdlc
export SANDBOX=/tmp/ai-sdlc-sandbox
test -d "$SANDBOX" || { git init -q "$SANDBOX"; git -C "$SANDBOX" commit -q --allow-empty -m init; }
cd "$KIT"
```

Прочитайте: `template/hosts/README.md`, `template/hosts/pi/host.conf`,
`template/hosts/trae/host.conf`, `template/hosts/hosts.conf`.

## Шаги

1. Скопируйте заготовку адаптера: `cp -R template/hosts/pi template/hosts/mytool`.

2. Заполните `template/hosts/mytool/host.conf` под свой хост (значения — сверить с документацией хоста):

   ```text
   HOST_NAME=mytool
   HOST_STATUS=verify
   HOST_NEUTRAL_ROOT=.mytool/ai-sdlc
   HOST_RULES_DIR=.mytool/rules
   HOST_SKILLS_DIR=.mytool/skills
   HOST_MCP_PATH=.mytool/mcp.json
   HOST_MCP_TEMPLATE=hosts/mytool/mcp.json.tmpl
   HOST_MCP_MODE=merge-json
   HOST_MCP_JSON_KEY=mcpServers
   HOST_SUBAGENTS=verify
   HOST_HOOKS=verify
   ```

   Если профиль включает Graphify, добавьте `HOST_GRAPHIFY_PLATFORM` с платформой,
   которую действительно поддерживает установленный `graphify install --help`.
   Для этой лабораторной Graphify отключён.

3. Положите шаблон MCP-конфига **внутрь каталога хоста** (путь в `HOST_MCP_TEMPLATE` — относительно `template/`):

   ```bash
   printf '{\n  "mcpServers": {\n    "archcore": {\n      "command": "{{ARCHCORE_BIN}}",\n      "args": ["mcp", "--project", "{{REPO_PATH}}"]\n    }\n  }\n}\n' > template/hosts/mytool/mcp.json.tmpl
   ```

4. Добавьте имя хоста в реестр:

   ```bash
   sed -i.bak 's/^HOSTS="\(.*\)"/HOSTS="\1 mytool"/' template/hosts/hosts.conf
   grep '^HOSTS=' template/hosts/hosts.conf   # ожидаем: ... pi mytool"
   rm -f template/hosts/hosts.conf.bak
   ```

5. Добавьте профиль с добавочным разделом правил (без второй YAML-шапки):

   ```bash
   mkdir -p template/profiles/mytool/rules
   printf 'DOC_ROOT_DEFAULT=docs\nRUN_GRAPHIFY_INSTALL=0\n' > template/profiles/mytool/profile.conf
   printf '# Профиль mytool\n\nДокументация проекта находится в docs; общие гейты сохраняются.\n' > template/profiles/mytool/rules/sdlc-core.md
   ```

6. Проверьте предпросмотр раскладки и чистоту песочницы (dry-run ничего не пишет):

   ```bash
   ./bootstrap.sh --repo "$SANDBOX" --host mytool --profile mytool --dry-run
   ls -A "$SANDBOX" | grep -v '^.git$' || echo "песочница чиста"
   ```

   Пути должны соответствовать `host.conf` (`.mytool/rules`, `.mytool/ai-sdlc/...`).

7. Проверьте fail-first (запись происходить не должна):

   ```bash
   ./bootstrap.sh --repo "$SANDBOX" --host nosuchhost --dry-run; echo "exit=$?"
   ```

   Ожидается ошибка и ненулевой код выхода. Затем временно очистите `HOST_MCP_TEMPLATE` при
   `HOST_MCP_MODE != none` и повторите dry-run — тоже отказ; верните значение обратно.

8. Прогоните проверки kit:

   ```bash
   make lint
   make test
   make verify
   ```

   `make verify` проверяет: dry-run чист → apply+baseline → повторный apply (идемпотентность) →
   дерево. Archcore CLI обязателен в `PATH`; эти проверки не доказывают работу
   MCP-интеграции нового хоста.

9. Уберите экспериментальные артефакты, если адаптер был только учебным:

   ```bash
   rm -rf template/hosts/mytool template/profiles/mytool
   sed -i.bak 's/ mytool//' template/hosts/hosts.conf && rm -f template/hosts/hosts.conf.bak
   ```

## Ожидаемый результат

- Новый адаптер `template/hosts/mytool/` с корректным `host.conf` и шаблоном MCP внутри каталога.
- Имя хоста добавлено в `hosts.conf`; профиль дополняет базовое правило, не заменяя ядро.
- `--dry-run` показывает нейтральный корень `.mytool/ai-sdlc` и не пишет в песочницу.
- Неизвестный хост и отсутствие шаблона MCP дают fail-first с ненулевым кодом.
- `make verify` зелёный, дерево идемпотентно.

## Критерии готовности

- [ ] `host.conf` заполнен; `HOST_STATUS=verify`, `HOST_MCP_TEMPLATE` — путь относительно `template/`.
- [ ] Шаблон MCP-конфига лежит внутри каталога хоста.
- [ ] Имя хоста добавлено в `hosts.conf`.
- [ ] `--dry-run` раскладывает контур в нейтральный корень и не оставляет файлов.
- [ ] `--host nosuchhost` падает fail-first (ненулевой код, запись не выполнена).
- [ ] Отсутствие шаблона MCP при `HOST_MCP_MODE != none` падает fail-first.
- [ ] `make lint`, `make test` и `make verify` проходят; повторный apply идемпотентен.
- [ ] Экспериментальные файлы не оставлены в kit без необходимости.
