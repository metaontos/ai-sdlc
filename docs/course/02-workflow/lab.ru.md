[English](lab.md) | **Русский**

# Лабораторная работа — Модуль 02

## Цель

Провести маленькую `standard`-фичу в песочнице по полному циклу
`intake → spec → design → design gate → утверждение → plan → implementation → convergence → verification`
и зафиксировать строки `triage:`/`context:` и evidence bundle.

## Подготовка

- Песочница: `$SANDBOX=/tmp/ai-sdlc-sandbox` — git-репозиторий с применённым контуром.
- Проверьте, что доступны правила и пакет спецификации:

```bash
export SANDBOX=/tmp/ai-sdlc-sandbox
test -d "$SANDBOX/.trae" && echo "контур на месте"
test -d "$SANDBOX/.trae/ai-sdlc/spec-package" && echo "spec-package на месте"
test -d "$SANDBOX/.archcore" && echo ".archcore готов"
```

- Определите тривиальную фичу с изменением исходного кода, например: «функция
  `normalize_email(x)` приводит адрес к нижнему регистру и обрезает пробелы».
- Kit: `<PATH_TO_AI_SDLC>`.

## Шаги

1. **Triage.** Сформулируйте задачу и объявите классификацию. Изменится исходный код
   в одном модуле → `standard`; объявите skills `design, plan, tdd, review`:

   ```text
   triage: scope=standard, loading=design,plan,tdd,review
   ```

2. **Context.** Соберите контекст под scope и объявите строку (по
   `../../../template/context/compilation.md`):

   ```text
   context: scope=standard, sources=[.archcore/SPEC-001, docs/spec/...], graph=off
   ```

3. **Design → спека.** Через Archcore MCP (`create_document`, `type: spec`) создайте
   `SPEC.md` в `.archcore/` как `draft` с одной клаузой:

   ```text
   ## R-001
   Система MUST приводить email к нижнему регистру и обрезать пробелы.
   ```

   Прямой файловой записи в `.archcore/*.md` быть не должно.

4. **Design gate.** Запустите `egm-review`: рой read-only персон
   (`egm-zoom-out`, `egm-comprehension`, `egm-critic`, `egm-readiness`) — каждая получает
   только путь к спеке и свою персону. Соберите findings `[BLOCK|FIX|NIT]` и запишите
   отчёт в `.archcore/` (`type: research`, `directory: process/reviews`).
   Если инструмент субагентов недоступен — **остановитесь**, ревью не подменяйте рассуждением.

5. **Закройте `BLOCK`.** Дождитесь, чтобы `BLOCK` не осталось; `FIX`/`NIT` либо закройте,
   либо явно отложите с причиной.

6. **Spec approval gate.** Получите явное утверждение спеки пользователем; статус пакета
   `review → approved`, точный шаг фиксируется полем `lifecycle: approved`.

7. **Plan gate.** Через MCP создайте `PLAN.md` в `.archcore/` с задачами и приёмкой;
   получите явное утверждение плана. До этого момента код не меняйте.

8. **TDD.** По плану напишите тест и реализацию, поднимайте статус до `implemented`:

   ```bash
   cd "$SANDBOX"
   printf '%s\n' 'def normalize_email(x): return x.strip().lower()' > normalize.py
   printf '%s\n' 'from normalize import normalize_email' \
                 'def test_norm(): assert normalize_email(" A@B.RU ") == "a@b.ru"' > test_normalize.py
   python3 -m pytest -q
   ```

9. **Convergence.** Сведите код и спеку: каждая клауза реализована или отложена с причиной;
   нет «кода вне спеки»; связи `TRACE` восстановлены (в `SPEC.md` Trace links добавьте
   `normalize.py implements R-001` и `test_normalize.py verifies R-001`); расхождения
   разрешите `code-wrong`/`spec-wrong`. Запишите результат в evidence bundle.

10. **Review gate.** Запустите review-skill хост-агента против ветки: код и качество, соответствие
    `.archcore/` в обе стороны, структурная проверка. Ожидаемый отчёт —
    `BLOCK`/`FIX`/`NIT`; `BLOCK` закройте.

11. **Evidence bundle.** Оформите запись в `.archcore/` (`process/evidence`):

    ```text
    EVIDENCE: implement
    SPEC: SPEC-001 (lifecycle=implemented)
    DATE: <YYYY-MM-DD>
    CHECKS
    - tests: python3 -m pytest -q → 1 passed
    TRACE
    - orphans: 0; uncovered requirements: 0
    SECURITY
    - secrets: none; licenses: ok; privacy: none
    OPEN ITEMS
    - review gate: BLOCK закрыты, FIX отложены с причиной
    ```

12. **Approval gate.** `commit`/`push`/`merge`/PR/deploy — **только** с явного разрешения
    пользователя. Без разрешения остановитесь.

## Ожидаемый результат

- В логе диалога присутствуют строки `triage: scope=standard, ...` и `context: scope=standard, ...`.
- В `.archcore/` созданы: спека (`spec`), отчёт Goldfish (`research`, `process/reviews`),
  план (`plan`), evidence bundle (`evidence`, `process/evidence`).
- Спека проходит шкалу `draft → review → approved → implemented`; в `SPEC.md` есть связи
  `implements`/`verifies` для `R-001`; шаг виден в `lifecycle:`.
- Код и тест написаны только после утверждения плана; evidence bundle заполнен.

## Критерии готовности

- [ ] Объявлены строки `triage:` и `context:` с корректным scope.
- [ ] Спека создана через MCP и прямой file-write в `.archcore/**` не выполнялся.
- [ ] Проведён `egm-review` роем персон с нулевым контекстом; отчёт в `.archcore/`.
- [ ] `BLOCK` закрыты до утверждения спеки; spec approval зафиксирован.
- [ ] `PLAN.md` создан и утверждён до первой правки кода.
- [ ] Реализация покрыта тестом; тест зелёный.
- [ ] Convergence выполнен; расхождения разрешены `code-wrong`/`spec-wrong`.
- [ ] review-skill хост-агента проведён против ветки; findings закрыты или отложены с причиной.
- [ ] Evidence bundle заполнен и воспроизводим (команды + результат).
- [ ] `commit`/`push`/`merge` не выполнялись без явного разрешения пользователя.

Разбор темы — в [README.md](README.ru.md), самопроверка — в [quiz.md](quiz.ru.md).
