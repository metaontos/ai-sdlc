# Модуль 04 — лабораторная: security gate, метрики, дрейф

## Цель

Пройти security/privacy/licensing gate на собственном диффе в песочнице, снять метрики SDD
read-only инструментом и оформить запись о дрейфе в правильном виде (артефакт, а не «пометка в чате»).

## Подготовка

- Песочница `$SANDBOX` = `/tmp/ai-sdlc-sandbox` — git-репозиторий с применённым контуром.
- Kit = `/Users/aleksandrelizarov/Documents/ai-sdlc`.
- В `PATH`: `git`, `python3`, при желании `rg`.

Задайте переменные:

```bash
export SANDBOX=/tmp/ai-sdlc-sandbox
export KIT=/Users/aleksandrelizarov/Documents/ai-sdlc
test -d "$SANDBOX" || { git init -q "$SANDBOX" && git -C "$SANDBOX" commit -q --allow-empty -m init; }
ls "$SANDBOX/.trae" >/dev/null && echo "контур на месте"
```

Прочитайте перед работой:
`$KIT/template/spec-package/security-checklist.md`, `$KIT/template/spec-package/observation-loop.md`,
`$KIT/template/metrics/sdd-metrics.md`.

## Шаги

1. Создайте изменение в песочнице и поставьте его в индекс, чтобы получить дифф для проверки:

   ```bash
   cd "$SANDBOX"
   printf 'def token():\n    return "PLACEHOLDER"\n' > sample.py
   git add sample.py
   git diff --cached
   ```

2. **Секреты.** Прогоните сканер по индексу и найдите потенциальные секреты:

   ```bash
   git diff --cached | rg -i 'api[_-]?key|secret|token|password' || true
   ```

   Если найдено реальное значение — это `BLOCK`: уберите его, оставив только ссылку на переменную окружения.

3. **PII.** Пункты чеклиста: определены ли категории персональных данных, основание обработки,
   срок хранения; не попадает ли PII в логи/метрики/ошибки. Отметьте результат по каждому пункту.

4. **Лицензии и supply chain.** Проверьте новый зависимый пакет (если есть) на совместимость
   лицензии и фиксацию версии (lock-файл). Пример (сверить со стеком):

   ```bash
   cd "$SANDBOX"
   # npx license-checker --summary   # если проект на Node
   # uv pip list --format=json | jq 'length'   # если проект на Python
   ```

5. **Authority boundaries.** Подтвердите: нет необратимых операций (production/БД/deploy) без
   явного разрешения; агент не правил правила/CI в обход гейта.

6. **Результат гейта.** Соберите `security:`-секцию evidence bundle по формату
   `$KIT/template/spec-package/evidence-bundle.md` (поля `secrets`, `licenses`, `privacy`,
   а также `OPEN ITEMS`, если что-то не проверено, с причиной):

   ```text
   EVIDENCE: security
   SECURITY
   - secrets: none; licenses: ok; privacy: не затрагивает PII
   OPEN ITEMS
   - SBOM не снят: сканер недоступен в песочнице
   ```

7. **Метрики.** Снимите read-only метрики и трассируемость по песочнице:

   ```bash
   cd "$KIT"
   python3 template/tools/sdd_audit.py --repo "$SANDBOX" --trace --metrics
   ```

   Запишите trace completeness, orphan-требования/документы и число коммитов документации.
   Spec churn этот инструмент не вычисляет: нужна история пакета после `approved`.
   `gate pass rate`/`rework rate`/`lead time` требуют журнала гейтов и снимаются вручную.

8. **Оформление дрейфа.** Выберите один вид дрейфа (spec-drift / observation-drift /
   temporal-drift), который мог бы возникнуть по вашему изменению, и оформите его как
   **запись о дрейфе**: новый пакет (или `update_document` с обоснованием), а старый — `superseded`
   со связью `supersedes`. Пишите в `.archcore/` только через Archcore MCP, не прямым file-write.

9. Уберите временный артефакт из индекса:

   ```bash
   cd "$SANDBOX"
   git restore --staged sample.py && rm -f sample.py
   ```

## Ожидаемый результат

- Пройденный (или обоснованно остановленный) security-гейт с зафиксированной `security:`-секцией.
- Снятые значения метрик: trace completeness и orphan count не «в лоб», а с пояснением источника.
- Запись о дрейфе, оформленная как пакет/связь, а не как молчаливая правка кода.

## Критерии готовности

- [ ] Секреты проверены по индексу; при находке — сняты из диффа (`BLOCK` не замалчивается).
- [ ] Пункты PII отмечены; лицензии/версии проверены или помечены `OPEN ITEMS` с причиной.
- [ ] `security:`-секция evidence bundle составлена по формату.
- [ ] `sdd_audit.py --trace --metrics` запущен, значения выписаны.
- [ ] Указано, какие метрики инструмент не считает и почему.
- [ ] Дрейф оформлен как артефакт со связью `supersedes`; соблюдён запрет прямого file-write в `.archcore/`.
- [ ] Временные файлы не оставлены в песочнице.
