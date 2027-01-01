[English](README.md) | **Русский**

# Модуль 05 — Развитие kit (контрибьютор)

Модуль для того, кто меняет **сам kit**, а не целевой репозиторий: правит шаблоны, добавляет
хост-адаптер или профиль, обновляет ядро процесса. Здесь важно не сломать переносимость и
идемпотентность. Kit = `<PATH_TO_AI_SDLC>`.

## Цели обучения

После модуля вы:

- понимаете, что единственный владелец шаблонов процесса — `template/`, и правка процесса
  делается там, а не в целевом репозитории;
- умеете собрать новый хост-адаптер `template/hosts/<NAME>/` с корректным `host.conf`;
- понимаете механику профилей (`--profile`) и плейбуков по стекам;
- безопасно меняете ядро: host-нейтральные токены, обновление `DECISIONS.md`/`CHANGELOG.md`,
  сохранение `make verify`.

## Предпосылки

- Пройден модуль [04](../04-governance/README.ru.md): гейты, контракты, наблюдаемость.
- Kit склонирован локально; в `PATH`: `bash`, `git`, `python3`, `grep`, `sed`, `archcore`.
- Песочница `$SANDBOX` = `/tmp/ai-sdlc-sandbox` — git-репозиторий для проверки раскатки.
- Опционально: `shellcheck` (для `make lint`).
- Прочитаны: [README.md](../../../README.ru.md), [METHODOLOGY.md](../../../METHODOLOGY.ru.md) §9, §13,
  [DECISIONS.md](../../../DECISIONS.ru.md), [CHANGELOG.md](../../../CHANGELOG.ru.md).

## Урок 1. Как устроен kit для правок

**Один владелец шаблонов.** `template/` — единственный источник шаблонов процесса (консолидация
kit'ов, D-k10). Изменение процесса — это правка `template/`, затем **раскатка** `bootstrap.sh`
по целевым репозиториям. Править целевой репозиторий вместо шаблона нельзя: следующий прогон
затрёт правку, а сама правка не попадёт к остальным репозиториям.

Порядок изменения процесса (METHODOLOGY §9):

1. правь шаблоны в `template/`;
2. прогони `bootstrap.sh` по целевым репозиториям (идемпотентно);
3. обнови [DECISIONS.md](../../../DECISIONS.ru.md), если менялось решение ядра.

**Идемпотентность.** `bootstrap.sh` пишет файлы через `write_text`, который возвращает
`created | updated | unchanged`; повторный прогон без изменений источника не меняет дерево.
Именно на это опирается приёмка (CHECKLIST) и цель `make verify`.

**Проверки.** Из каталога kit:

```bash
make test     # регрессии, включая профиль, входы аудитора и воспроизводимость лабы
make verify   # dry-run чист → apply+baseline → повторный apply (Archcore CLI обязателен)
make lint     # shellcheck bootstrap.sh (если установлен; иначе пропуск)
make audit REPO=/abs/path   # read-only трассируемость/метрики
```

`make verify` требует `archcore` в PATH: bootstrap проверяет наличие CLI и включает
его путь в MCP-конфигурацию. `archcore init` выполняется отдельно. `make test`
изолирует внешние CLI в тестовых fixtures и не подтверждает живое MCP-подключение.

## Урок 2. Добавить хост-адаптер

Контур агент-агностичен: `template/hosts/<NAME>/host.conf` (`KEY=VALUE`) задаёт раскладку,
а каноническое содержимое (spec-package, contracts, context, metrics, tools, agents, playbooks,
hosts) кладётся в нейтральный корень. Порядок (из
[hosts/README.md](../../../template/hosts/README.md)):

1. Скопируйте `template/hosts/pi/` как заготовку.
2. Заполните `host.conf` (эталон — [trae/host.conf](../../../template/hosts/trae/host.conf)):

   ```text
   HOST_NAME            имя хоста (= имя каталога)
   HOST_GRAPHIFY_PLATFORM платформа Graphify для RUN_GRAPHIFY_INSTALL=1
   HOST_STATUS          reference | verify
   HOST_NEUTRAL_ROOT    куда класть каноническое содержимое (.ai-sdlc)
   HOST_RULES_DIR       каталог файлов правил (.ai-sdlc/rules)
   HOST_SKILLS_DIR      каталог процедур/skill (.ai-sdlc/skills)
   HOST_MCP_PATH        путь MCP-конфига в целевом репозитории
   HOST_MCP_TEMPLATE    шаблон MCP-конфига (путь относительно template/)
   HOST_MCP_MODE        merge-json | write-file | none
   HOST_MCP_JSON_KEY    (merge-json) ключ-контейнер: mcpServers | mcp
   HOST_MCP_JSON_UNION  (merge-json, опц.) ключи-списки для объединения
   HOST_SUBAGENTS       yes | no | verify
   HOST_HOOKS           <фаза/механизм>
   ```

3. Если MCP объявляется файлом — положите шаблон **внутрь каталога хоста** и укажите его в
   `HOST_MCP_TEMPLATE` как путь **относительно `template/`** (например `hosts/mytool/mcp.json.tmpl`),
   задайте `HOST_MCP_MODE`. Отсутствие шаблона при `HOST_MCP_MODE != none` — **fail-first** до
   любых записей.
4. Добавьте имя хоста в реестр [hosts.conf](../../../template/hosts/hosts.conf):

   ```text
   HOSTS="trae codex opencode pi mytool"
   ```

5. Пометьте `HOST_STATUS=verify`, пока раскладка не проверена на живом хосте.

**Fail-first поведение** (bootstrap.sh): неизвестный хост (нет в `hosts.conf` или нет каталога)
— ошибка до записи в целевой репозиторий; отсутствие `host.conf` — ошибка; отсутствие шаблона
MCP при `HOST_MCP_MODE != none` — ошибка.

## Урок 3. Профили и плейбуки

**Профиль** выражает специфику семейства проектов и активируется флагом `--profile NAME`:

- `template/profiles/<NAME>/rules/*.md` накладываются **поверх** базовых правил
  (`template/rules/*.md`); одноимённый файл дополняется разделом профиля в конце,
  общие правила и инварианты не заменяются;
- `template/profiles/<NAME>/profile.conf` задаёт дефолты `DOC_ROOT_DEFAULT` и
  `RUN_GRAPHIFY_INSTALL`.

Пример — [algoinsight/profile.conf](../../../template/profiles/algoinsight/profile.conf):
`DOC_ROOT_DEFAULT=docs`, `RUN_GRAPHIFY_INSTALL=1`; профиль дополняет `rules/sdlc-core.md`
(locus, глоссарий, формулировка «несколько репозиториев») и соответствует семейству
bricks/prediction/engine, `topology=multi-module`, авто-`graphify install`.
Платформа берётся из `HOST_GRAPHIFY_PLATFORM` адаптера; её отсутствие при запросе
Graphify — fail-first. Добавочный раздел одноимённого правила не содержит второй YAML-шапки.

Неизвестный профиль — **fail-first**, без записи в целевой репозиторий (проверка `--profile`
идёт до мутаций). Порядок применения в bootstrap: сначала базовые правила, затем `*.md` профиля.

**Плейбуки по стекам** — `template/playbooks/{python,node,ios,android,kotlin-jvm,web}.md`; это
шпаргалки команд test/lint/build/typecheck (для web — целевой Baseline MWG и advisory-скан
legacy). Правила ([playbooks/README.md](../../../template/playbooks/README.md)):
сначала определи стек по файлам-маркерам; в монорепо запускай из корня модуля; **не выдумывай
команды** — если маркер не найден, сообщи, что стек не определён.

## Урок 4. Безопасное изменение ядра

Правки ядра (`rules/sdlc-core.md`, `rules/sdlc-gates.md`, managed-блок `agents-sdlc-block.md`)
не должны зависеть от хоста.

- **Host-нейтральные токены.** В шаблонах используйте `{{NEUTRAL_ROOT}}`, `{{RULES_DIR}}`,
  `{{SKILLS_DIR}}` (а также `{{DOC_ROOT}}`, `{{PROJECT_NAME}}`, `{{REPO_PATH}}`, `{{ARCHCORE_BIN}}`,
  `{{BASELINE_TARGET}}`, `{{HOST}}`, `{{HOST_STATUS}}`). Адаптер подставит значения из `host.conf`;
  host-специфичных путей в правилах быть не должно.
- **Обновляйте документы решений.** Решение ядра — в [DECISIONS.md](../../../DECISIONS.ru.md)
  (нумерация `D-kN`), изменение состава/поведения — в [CHANGELOG.md](../../../CHANGELOG.ru.md)
  (Keep a Changelog / SemVer).
- **Не ломайте `verify`.** После правки прогоняйте `make verify` и `make lint`; идемпотентность —
  инвариант ядра (см. раздел «Инвариант ядра» в DECISIONS.md), не нарушайте её (единый формат
  JSON при `merge-json`, детерминированные записи).
- **Не вводите forward-compat заглушки.** Не добавляйте пустые абстракции/ветки «на будущее»:
  механизм вводится под реальную потребность, иначе растёт непроверяемая поверхность.
- Меняете поведение гейта — синхронизируйте `sdlc-gates.md` и §4 [METHODOLOGY.md](../../../METHODOLOGY.ru.md).

## Ключевые артефакты и ссылки

| Артефакт | Путь в kit | Назначение |
|---|---|---|
| Скрипт раскатки | [bootstrap.sh](../../../bootstrap.sh) | идемпотентное применение контура |
| Обёртки проверок | [Makefile](../../../Makefile) | help/bootstrap/dry-run/verify/audit/lint/test |
| Реестр хостов | [template/hosts/hosts.conf](../../../template/hosts/hosts.conf) | список поддерживаемых хостов |
| Контракт хоста | [template/hosts/README.md](../../../template/hosts/README.md) | поля `host.conf`, порядок добавления |
| Эталон адаптера | [template/hosts/trae/host.conf](../../../template/hosts/trae/host.conf) | TRAE (reference) |
| Заготовка адаптера | [template/hosts/pi/](../../../template/hosts/pi) | статус `verify` |
| Профиль | [template/profiles/algoinsight/profile.conf](../../../template/profiles/algoinsight/profile.conf) | пример профиля |
| Плейбуки | [template/playbooks/README.md](../../../template/playbooks/README.md) | команды по стекам |
| Решения и изменения | [DECISIONS.md](../../../DECISIONS.ru.md), [CHANGELOG.md](../../../CHANGELOG.ru.md) | ядро процесса |
| Приёмка | [CHECKLIST.md](../../../CHECKLIST.ru.md) | критерии установки |
| Ядро kit | [README.md](../../../README.ru.md), [METHODOLOGY.md](../../../METHODOLOGY.ru.md) | §9, §11, §13 |
| Соседний модуль | [../04-governance/README.md](../04-governance/README.ru.md) | гейты и наблюдаемость |

## Типичные ошибки

- Править целевой репозиторий вместо `template/` — правка не переносится и затирается прогоном.
- Забыть добавить имя хоста в `hosts.conf` или не указать `HOST_MCP_TEMPLATE` — `fail-first`.
- Класть шаблон MCP-конфига вне каталога хоста или указывать путь не относительно `template/`.
- Ставить `HOST_STATUS=reference` адаптеру, не проверенному на живом хосте (нужно `verify`).
- Оставлять host-специфичные пути в `sdlc-core.md`/`sdlc-gates.md` вместо токенов.
- Менять поведение процесса без записи в `DECISIONS.md`/`CHANGELOG.md`.
- Вводить абстракции «на будущее», ломая идемпотентность или усложняя непроверяемое.
- Выдумывать команды в плейбуке вместо сообщения «стек не определён».
