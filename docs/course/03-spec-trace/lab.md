# Лабораторная работа — Модуль 03

## Цель

Составить `SPEC.md` и `TRACE` (frontmatter с `lifecycle:`) для маленькой фичи в песочнице,
запустить `sdd_audit.py --trace` и найти/закрыть orphan-требования и критерии AC.

## Подготовка

- Песочница `$SANDBOX=/tmp/ai-sdlc-sandbox` (git-репозиторий, контур применён).
- Kit `$KIT=/Users/aleksandrelizarov/Documents/ai-sdlc` — из его корня запускается аудит;
  инструмент read-only, требуется `python3` (stdlib).
- Спека кладётся в locus `docs/spec/` (правится как есть). Документы `.archcore/` создаются
  **только** через Archcore MCP — прямой file-write запрещён.

```bash
export SANDBOX=/tmp/ai-sdlc-sandbox
export KIT=/Users/aleksandrelizarov/Documents/ai-sdlc
test -x "$KIT/template/tools/sdd_audit.py" || echo "проверь путь к kit"
```

## Шаги

1. Создайте каталог locus и `SPEC.md` фичи «нормализация email»:

   ```bash
   mkdir -p "$SANDBOX/docs/spec/feature-1"
   ```

   Содержимое `$SANDBOX/docs/spec/feature-1/SPEC.md`:

   ```markdown
   ---
   id: SPEC-001
   title: Normalize email
   status: draft            # грубая шкала инструмента
   lifecycle: review        # точный шаг жизненного цикла
   owner: designer
   created: 2026-10-30
   locus: docs/spec
   ---

   # Problem
   Адреса email приходят с разным регистром и пробелами.

   # Functional requirements

   ## R-001
   Система MUST приводить email к нижнему регистру и обрезать пробелы.

   ## R-002
   Система MUST отклонять адреса без символа `@`.

   # Acceptance criteria

   - AC-001 ← R-001: тест на `" A@B.RU "` даёт `"a@b.ru"`.
   - AC-002 ← R-002: тест на `"invalid"` даёт ошибку.

   # Trace links

   - SPEC-001 derives-from ADR-001
   - normalize.py implements R-001
   - test_normalize.py verifies R-001
   ```

   Клаузы `R-001`/`R-002` нормативны (MUST) и проверяемы; связи типизированы.

2. Запустите аудит трассируемости:

   ```bash
   python3 "$KIT/template/tools/sdd_audit.py" --repo "$SANDBOX" --trace
   ```

3. Найдите orphans. Ожидаемый вывод:
   `orphan-требования (3): SPEC-001/AC-001, SPEC-001/AC-002, SPEC-001/R-002`.
   Всего объявлено четыре элемента, покрытие — `0.25`. `R-001` покрыто
   (`implements`/`verifies`), `SPEC-001` не orphan (связан ребром `derives-from`).
   Парсер считает критерии `AC` такими же проверяемыми элементами: им тоже нужны
   обе связи. Символические ID здесь демонстрируют TRACE, не доказывают выполнение тестов.

4. Закройте orphans, добавив недостающие связи в конец секции `Trace links` в `SPEC.md`
   (отложенные элементы должны иметь объяснение в evidence bundle):

   ```markdown
   - validate.py implements R-002
   - test_validate.py verifies R-002
   - normalize.py implements AC-001
   - test_normalize.py verifies AC-001
   - validate.py implements AC-002
   - test_validate.py verifies AC-002
   ```

5. Повторите аудит — `orphan-требования (0): <нет>`, покрытие `1.0`:

   ```bash
   python3 "$KIT/template/tools/sdd_audit.py" --repo "$SANDBOX" --trace
   python3 "$KIT/template/tools/sdd_audit.py" --repo "$SANDBOX" --trace --json
   ```

6. Снимите метрики (ожидается `по lifecycle: {'review': 1}`), проверьте ограниченный
   обход корней и обёртку `make`:

   ```bash
   python3 "$KIT/template/tools/sdd_audit.py" --repo "$SANDBOX" --metrics
   python3 "$KIT/template/tools/sdd_audit.py" --repo "$SANDBOX" --docs-root docs/spec --trace
   cd "$KIT" && make audit REPO="$SANDBOX"
   ```

7. Зафиксируйте результат в evidence bundle (в целевом репозитории — в `.archcore/`,
   `process/evidence`, через MCP):

   ```text
   EVIDENCE: implement
   SPEC: SPEC-001 (lifecycle=review)
   DATE: 2026-10-30
   TRACE
   - orphans: 0; uncovered requirements: 0
   ```

## Ожидаемый результат

- Есть `$SANDBOX/docs/spec/feature-1/SPEC.md` с frontmatter (включая `lifecycle:`) и
  типизированными связями в секции Trace links.
- Первый прогон `--trace` показывает три orphan-элемента: `SPEC-001/R-002`,
  `SPEC-001/AC-001`, `SPEC-001/AC-002`; после добавления всех шести связей
  повторный прогон показывает orphans: 0, completeness: 1.0.
- `--metrics` показывает распределение по `lifecycle` (в нём есть `review`).
- Команда `make audit REPO=$SANDBOX` из корня kit отрабатывает без ошибок.

## Критерии готовности

- [ ] `SPEC.md` содержит frontmatter с полями `id`, `status`, `lifecycle`, `owner`, `locus`.
- [ ] Клаузы `R-001`/`R-002` нормативны (MUST/SHOULD/MAY) и имеют ID.
- [ ] Связи записаны типизированно (`implements`, `verifies`, `derives-from`).
- [ ] Первый прогон `--trace` обнаружил `R-002` и оба `AC` с областью `SPEC-001`;
      все orphans закрыты (или явно отложены с причиной в evidence bundle).
- [ ] Повторный `--trace` даёт orphans: 0; `--metrics` читает `lifecycle` из шапки.
- [ ] Проверены `--json`, `--docs-root` и `make audit REPO=$SANDBOX`.
- [ ] Прямой file-write в `.archcore/**` не выполнялся.

Разбор темы — в [README.md](README.md), самопроверка — в [quiz.md](quiz.md).
