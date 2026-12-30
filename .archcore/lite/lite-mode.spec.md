---
title: "Режим AI-SDLC Lite"
status: accepted
tags:
  - "kit"
  - "lite"
surface: interface
---

# Meta

id: SPEC-LITE-001
lifecycle: implemented
owner: kit maintainers
created: 2026-12-30
locus: .archcore/lite

# Purpose & Scope

Полный контур ставит в проект для TRAE 38 файлов и требует для обычной задачи ревью персонами, пакет доказательств и convergence. Для небольшого проекта с одним владельцем это лишнее. Режим `lite` даёт одно правило процесса и сохраняет главное: спецификацию, согласие владельца до кода, тесты и запрет публикации без разрешения.

Depended on by: @bootstrap.sh, правила и managed-блок целевого проекта, @template/tools/toolkit-drift.py.

Термины: **режим** — состав контура, `full` или `lite`; **главное правило** — `sdlc-core.md` для `full`, `ai-sdlc-lite.md` для `lite`; **владелец** — человек, который принимает решения по проекту.

Out of scope: отдельный репозиторий для Lite; изменение процесса `full`; профили и CI-шаблон в `lite`; смена режима в репозитории с несколькими хостами; переход AI Enterprise Kit и AI Marketing Kit на установщик; выпуск новой версии kit.

# Surface

- `bootstrap.sh --mode full|lite` — выбор режима.
- `ai-sdlc-lite.md` среди шаблонов правил — общее правило Lite.
- `agents-lite-block.md` среди шаблонов — короткий managed-блок с прежними маркерами.
- `{{MAIN_RULE}}` — токен пути к главному правилу; нужен @template/hosts/opencode/opencode.json.tmpl.
- `{{AGENTS_FILE}}` — токен корневого файла инструкций хоста; нужен правилу Lite.
- `manifest.json`, поле `mode` — установленный режим; `schema` остаётся `2`.

# Normative Behavior

## Выбор режима

- R-001: `bootstrap.sh` MUST принимать `--mode` со значением `full` или `lite`.
- R-002: WHEN `--mode` не задан, `bootstrap.sh` MUST взять режим из манифеста выбранного хоста, а без записи о режиме — `full`.
- R-003: WHEN выбран `full`, `bootstrap.sh` MUST создать прежние файлы с прежним содержимым; в манифесте добавляется только `mode`.
- R-004: `bootstrap.sh` MUST записать режим в манифест и показать его в выводе, включая `--dry-run`.

## Установка Lite

- R-005: WHEN выбран `lite`, `bootstrap.sh` MUST управлять только правилом Lite, managed-блоком, MCP-конфигом хоста, строкой `.gitignore` и манифестом.
- R-006: Managed-блок Lite MUST направлять агента к правилу Lite на каждом хосте из реестра.
- R-007: WHEN хост не объявляет MCP, `bootstrap.sh` MUST завершить установку и предупредить, что Archcore подключается вручную.

## Процесс Lite

- R-008: Агент MUST объявить размер до изменения: `small`, `debug` или `standard`.
- R-009: WHEN меняются поведение, команда, формат данных, хранение или права, агент MUST выбрать `standard`.
- R-010: WHEN размер `standard`, агент MUST создать через Archcore спецификацию с критериями и план с проверками в статусе `draft`.
- R-011: Агент MUST NOT менять код задачи `standard` до согласия владельца со спецификацией и планом.
- R-012: WHEN владелец согласился, агент MUST перевести оба документа в `accepted` и начать с падающего теста.
- R-013: WHEN код готов, агент MUST показать таблицу критериев, тестов и результатов, diff и список непроверенного.
- R-014: WHEN владелец принял результат, агент MUST удалить план через Archcore и сохранить спецификацию.
- R-015: Агент MUST NOT выполнять commit, push, merge, выпуск или удаление данных без разрешения владельца.
- R-016: Правило Lite MUST описывать отладку и проверку без Praxis; установленный Praxis остаётся необязательным помощником.
- R-017: Правило Lite MUST брать особенности проекта из корневого файла инструкций вне managed-блока; они не отменяют R-011 и R-015.
- R-030: Агент MUST NOT читать `.env` и файлы с секретами и выводить их содержимое.

## Смена режима

- R-018: WHEN явно задан другой режим, `bootstrap.sh` MUST поставить новый состав и удалить неизменённые файлы прежнего, записанные в манифесте.
- R-019: WHEN режим меняется, `bootstrap.sh` MUST оставить в MCP-конфиге ссылку только на новое главное правило.
- R-020: WHEN запущен `--dry-run`, `bootstrap.sh` MUST перечислить удаляемые файлы и ничего не изменить.
- R-021: WHEN режим меняется, `bootstrap.sh` MUST сохранить `.archcore/`, CI-workflow и пользовательские файлы.

# Constraints & Invariants

- Q-001: Повторный запуск с теми же параметрами MUST NOT менять дерево проекта ни в одном режиме.
- Q-002: Правило и managed-блок Lite вместе MUST содержать не более 700 слов; постоянно загружаемые правила `full` содержат 1463.
- Q-003: Общее правило MUST NOT упоминать конкретные проекты, их пути и команды.
- Q-004: В репозитории Invariant — один режим для всех хостов: корневой файл инструкций у них может быть общим.
- Q-005: `bootstrap.sh` MUST записывать манифест последним, чтобы прерванную смену режима можно было повторить.

# Failure Behavior

Каждый отказ происходит до первой записи или удаления.

- R-022: IF значение `--mode` неизвестно, THEN `bootstrap.sh` MUST отказать и назвать допустимые значения.
- R-023: IF режим `lite` сочетается с `--profile`, `--with-ci` или `--baseline-target`, THEN `bootstrap.sh` MUST отказать и назвать лишний флаг.
- R-024: IF удаляемый файл отличается от записи манифеста, THEN `bootstrap.sh` MUST отказать и перечислить изменённые файлы.
- R-025: IF главное правило другого режима есть в проекте, но не записано в манифесте, THEN `bootstrap.sh` MUST отказать и назвать файл.
- R-026: IF `ai-sdlc-lite.md` отличается от шаблона и не записан в манифесте, THEN `bootstrap.sh` MUST отказать, не заменяя файл.
- R-027: IF другой хост в репозитории использует другой режим, THEN `bootstrap.sh` MUST отказать и назвать этот хост.
- R-028: IF в манифесте указан профиль, THEN `bootstrap.sh` MUST отказать в переходе на `lite`.
- R-029: IF инструменты Archcore недоступны, THEN агент MUST остановить задачу `standard` до спецификации и попросить владельца подключить сервер.

# Conformance

Режим готов, когда выполнены все критерии:

- AC-001 (R-001–R-004, R-022): тесты выбора режима проходят; файлы `full` побайтно совпадают с установкой из `d2f955e`, кроме `manifest.json`.
- AC-002 (R-005–R-007, Q-001): для семи хостов состав Lite совпадает с эталоном, повторный запуск не меняет дерево.
- AC-003 (R-008–R-017, R-029, R-030, Q-002, Q-003): тест текста находит каждое обязательное положение и проверяет объём.
- AC-004 (R-018–R-021, Q-005): переходы `lite → full` и `full → lite` дают состав чистой установки, пользовательские файлы целы.
- AC-005 (R-023–R-028, Q-004): каждый отказ возвращает ненулевой код, дерево до и после одинаково.
- AC-006 (R-008–R-016): агент в TRAE проходит задачи `small` и `standard` в пробном репозитории без Praxis.

# Trace links

- `bootstrap.sh` implements SPEC-LITE-001
- `tests/test_round19_lite.py` verifies SPEC-LITE-001
- `bootstrap.sh` implements R-001
- `tests/test_round19_lite.py` verifies R-001
- `bootstrap.sh` implements R-002
- `tests/test_round19_lite.py` verifies R-002
- `bootstrap.sh` implements R-003
- `tests/test_round19_lite.py` verifies R-003
- `bootstrap.sh` implements R-004
- `tests/test_round19_lite.py` verifies R-004
- `bootstrap.sh` implements R-005
- `tests/test_round19_lite.py` verifies R-005
- `template/agents-lite-block.md` implements R-006
- `tests/test_round19_lite.py` verifies R-006
- `bootstrap.sh` implements R-007
- `tests/test_round19_lite.py` verifies R-007
- `template/rules/ai-sdlc-lite.md` implements R-008
- `tests/test_round19_lite.py` verifies R-008
- `template/rules/ai-sdlc-lite.md` implements R-009
- `tests/test_round19_lite.py` verifies R-009
- `template/rules/ai-sdlc-lite.md` implements R-010
- `tests/test_round19_lite.py` verifies R-010
- `template/rules/ai-sdlc-lite.md` implements R-011
- `tests/test_round19_lite.py` verifies R-011
- `template/rules/ai-sdlc-lite.md` implements R-012
- `tests/test_round19_lite.py` verifies R-012
- `template/rules/ai-sdlc-lite.md` implements R-013
- `tests/test_round19_lite.py` verifies R-013
- `template/rules/ai-sdlc-lite.md` implements R-014
- `tests/test_round19_lite.py` verifies R-014
- `template/rules/ai-sdlc-lite.md` implements R-015
- `tests/test_round19_lite.py` verifies R-015
- `template/rules/ai-sdlc-lite.md` implements R-016
- `tests/test_round19_lite.py` verifies R-016
- `template/rules/ai-sdlc-lite.md` implements R-017
- `tests/test_round19_lite.py` verifies R-017
- `bootstrap.sh` implements R-018
- `tests/test_round19_lite.py` verifies R-018
- `bootstrap.sh` implements R-019
- `tests/test_round19_lite.py` verifies R-019
- `bootstrap.sh` implements R-020
- `tests/test_round19_lite.py` verifies R-020
- `bootstrap.sh` implements R-021
- `tests/test_round19_lite.py` verifies R-021
- `bootstrap.sh` implements R-022
- `tests/test_round19_lite.py` verifies R-022
- `bootstrap.sh` implements R-023
- `tests/test_round19_lite.py` verifies R-023
- `bootstrap.sh` implements R-024
- `tests/test_round19_lite.py` verifies R-024
- `bootstrap.sh` implements R-025
- `tests/test_round19_lite.py` verifies R-025
- `bootstrap.sh` implements R-026
- `tests/test_round19_lite.py` verifies R-026
- `bootstrap.sh` implements R-027
- `tests/test_round19_lite.py` verifies R-027
- `bootstrap.sh` implements R-028
- `tests/test_round19_lite.py` verifies R-028
- `template/rules/ai-sdlc-lite.md` implements R-029
- `tests/test_round19_lite.py` verifies R-029
- `template/rules/ai-sdlc-lite.md` implements R-030
- `tests/test_round19_lite.py` verifies R-030
- `bootstrap.sh` implements Q-001
- `tests/test_round19_lite.py` verifies Q-001
- `template/rules/ai-sdlc-lite.md` implements Q-002
- `tests/test_round19_lite.py` verifies Q-002
- `template/rules/ai-sdlc-lite.md` implements Q-003
- `tests/test_round19_lite.py` verifies Q-003
- `bootstrap.sh` implements Q-004
- `tests/test_round19_lite.py` verifies Q-004
- `bootstrap.sh` implements Q-005
- `tests/test_round19_lite.py` verifies Q-005
