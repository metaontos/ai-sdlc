[English](README.md) | **Русский**

# Capstone — сквозной проект

Итоговый проект курса: провести реальное изменение через **полный жизненный цикл AI-SDLC**
на песочнице с применённым контуром и (для роли контрибьютора) расширить сам kit.
Capstone не добавляет новой теории — он проверяет, что вы умеете применять модули 00–05
целиком, не нарушая гейты и инварианты.

## Цель

- Собрать пакет спецификации, реализовать его, свести код и спеку (convergence) и
  подтвердить результат evidence-бандлом — с трассируемостью без orphan.
- (Часть B) Расширить kit новым хост-адаптером и профилем, сохранив идемпотентность
  (`make verify` зелёный) и переносимость.

## Предпосылки

- Пройдены модули [00](../00-orientation/README.ru.md) – [04](../04-governance/README.ru.md)
  (для части B — ещё [05](../05-contribute/README.ru.md)).
- Переменные:

  ```bash
  export KIT=<PATH_TO_AI_SDLC>
  export SANDBOX=/tmp/ai-sdlc-sandbox
  ```

- В `PATH`: `bash`, `git`, `python3`, `archcore`; опционально `shellcheck`.
- Песочница `$SANDBOX` — git-репозиторий (создаётся в лабе 00).

## Ограничения

- Ничего в целевом репозитории не правится «в обход» процесса: канонические документы —
  только через Archcore MCP (`create_document`/`add_relation`/`update_document`).
- `commit` / `push` / `merge` / PR / deploy — **только с явного разрешения** (approval gate).
- Секреты и `.env` не читаются; в промпты, логи и MCP-конфиг не попадают.
- Kit в части A не меняется; в части B — меняется только в `template/`.

---

## Часть A — сквозное изменение (оператор)

Возьмите небольшую, но настоящую задачу и проведите её через все девять стадий.
Пример темы: в песочнице (Node) добавить утилиту `slugify` с нормативными требованиями
и тестами.

### Задачи

1. **Intake / Discovery.** Зафиксируйте строки отчёта и соберите границы задачи:

   ```text
   triage:  scope=standard, loading=design,plan,tdd,review
   context: scope=standard, sources=[docs/spec/...], graph=off
   ```

2. **Specification.** Соберите пакет в `.archcore/` через MCP: `SPEC.md` по
   [SPEC.tmpl.md](../../../template/spec-package/SPEC.tmpl.md) с нормативными клаузами
   `R-001…` (MUST/SHOULD/MAY), критериями `AC-001 ← R-001` и разделом Trace links.
   Статус `draft → review`.

3. **Design gate.** Проведите Goldfish-ревью (`egm-review`): рой read-only персон
   (`egm-zoom-out`, `egm-comprehension`, `egm-critic`, `egm-readiness`) параллельно, findings
   `[BLOCK|FIX|NIT]`. Отчёт пишет только оркестратор, в `.archcore/` (`process/reviews`).
   Закройте все `BLOCK`.

4. **Spec approval gate.** Поднимите статус пакета `review → approved` (`lifecycle:` в секции `# Meta`),
   получив явное подтверждение пользователя.

5. **Architecture & design / Planning.** Заведите `DESIGN.md`/ADR при необходимости.
   Постройте `PLAN.md` с декомпозицией задач и приёмкой; пройдите **plan gate**.

6. **Implementation.** Реализуйте по плану в цикле `tdd`: тесты вперёд, затем код.
   Код не меняется до утверждения плана.

7. **Convergence.** Перед review сведите код и спеку: каждая клауза
   реализована или отложена с причиной; «кода вне спеки» нет; связи `TRACE` восстановлены;
   расхождения разрешены по `code-wrong`/`spec-wrong`. Соберите **evidence bundle**
   ([evidence-bundle.md](../../../template/spec-package/evidence-bundle.md)): тесты, линт,
   сборка, ручные проверки. Поднимите статусы до `implemented`.

8. **Review gate (Verification).** Прогоните review-skill хост-агента против ветки (диффа): spec match, lint,
   тесты, edges, security, scope; сверка ветки с `.archcore/` в обе стороны. Закройте
   `BLOCK`/`FIX`; без evidence bundle ревью не одобряется.

9. **Security/privacy/licensing gate и approval gate.** Проверьте секреты/PII/лицензии
   ([security-checklist.md](../../../template/spec-package/security-checklist.md)),
   запишите `security:`-секцию evidence. `commit`/`push`/`merge` — только с разрешения.

10. **Delivery & observation.** Переведите пакет в `verified`. Опишите, как замкнётся
    observation loop: какие сигналы проверяются после выката, что станет поводом для нового
    пакета, как оформляется дрейф (связь `supersedes`).

### Контроль трассируемости

```bash
make -C "$KIT" audit REPO="$SANDBOX"
python3 "$KIT/template/tools/sdd_audit.py" --repo "$SANDBOX" --trace --metrics
```

### Критерии готовности A

- [ ] Строки `triage:` и `context:` зафиксированы; scope выбран по правилу «меньший».
- [ ] `SPEC.md` содержит нормативные клаузы `R-*`, `AC-*` и раздел Trace links.
- [ ] Design gate пройден: отчёт Goldfish в `.archcore/`, все `BLOCK` закрыты.
- [ ] План утверждён до первой правки кода.
- [ ] Convergence проведена явно; расхождения разобраны; записи в evidence bundle.
- [ ] Evidence bundle собран на design/implement/review/security (воспроизводимо).
- [ ] `sdd_audit.py --trace` не находит orphan-требований (или каждый объяснён).
- [ ] Статусы доведены до `implemented`/`verified`; `lifecycle:` заполнен.
- [ ] Никаких `commit`/`push`/`merge` без явного разрешения.

---

## Часть B — расширение kit (контрибьютор)

Добавьте в kit новый хост-адаптер и профиль, не нарушив инвариант идемпотентности.

```bash
cd "$KIT"
cp -R template/hosts/pi template/hosts/acme          # заготовка адаптера
```

Заполните `template/hosts/acme/host.conf` под учебный хост: `HOST_STATUS=verify`,
нейтральный корень `.acme/ai-sdlc`, `HOST_MCP_MODE=merge-json`, `HOST_MCP_JSON_KEY=mcpServers`,
`HOST_MCP_TEMPLATE=hosts/acme/mcp.json.tmpl`. Положите шаблон MCP **внутрь каталога хоста**
и добавьте имя в `template/hosts/hosts.conf`:

```text
HOSTS="trae codex opencode pi acme"
```

Заведите профиль `template/profiles/acme/` (`profile.conf` + при необходимости правила
поверх базовых).

### Задачи

1. Соберите адаптер и профиль, соблюдая контракт хоста и правила из
   [hosts/README.md](../../../template/hosts/README.md).
2. Проверьте раскладку и отказы:

   ```bash
   ./bootstrap.sh --repo "$SANDBOX" --host acme --profile acme --dry-run
   ./bootstrap.sh --repo "$SANDBOX" --host nosuchhost --dry-run; echo "exit=$?"   # fail-first
   ```

3. Убедитесь, что правила не содержат host-специфичных путей (только токены).
4. Зафиксируйте решение ядра в [DECISIONS.md](../../../DECISIONS.ru.md) (нумерация `D-kN`)
   и изменение состава/поведения — в [CHANGELOG.md](../../../CHANGELOG.ru.md).
5. Прогоните проверки kit:

   ```bash
   make lint
   make verify
   ```

### Критерии готовности B

- [ ] `template/hosts/acme/host.conf` заполнен; `HOST_STATUS=verify`; `HOST_MCP_TEMPLATE` —
      путь относительно `template/`; шаблон MCP лежит внутри каталога хоста.
- [ ] Имя хоста добавлено в `hosts.conf`.
- [ ] `--dry-run` кладёт контур в нейтральный корень и **не пишет** в песочницу.
- [ ] Неизвестный хост и отсутствие шаблона MCP при `HOST_MCP_MODE != none` дают fail-first.
- [ ] `DECISIONS.md` и `CHANGELOG.md` обновлены.
- [ ] `make verify` зелёный; повторный apply идемпотентен (`git status --porcelain` пуст).
- [ ] Экспериментальные файлы убраны, если адаптер был только учебным.

---

## Рубрика оценивания

| Уровень | Признак |
|---|---|
| Не сдано | есть `BLOCK`, нарушен гейт, evidence отсутствует, orphan-требования не объяснены |
| Порог | части A достаточно для роли оператора; все критерии A выполнены |
| Отлично | A + B выполнены; трассируемость полная, `make verify` и `make lint` зелёные |

## Итог

После capstone вы умеете: применять контур к репозиторию, вести изменение по циклу SDD
с гейтами, собирать пакет спецификации с трассируемостью, подтверждать результат evidence,
замыкать observation loop и (как контрибьютор) безопасно развивать сам kit.

Одностраничная выжимка — [cheat-sheet.md](../cheat-sheet.ru.md); индекс курса —
[README.md](../README.ru.md).
