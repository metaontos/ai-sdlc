[English](web.md) | **Русский**

# Playbook: Web (браузерная платформа)

Стек: web-приложения и страницы, где важна поддержка платформенных возможностей
(Baseline). Команды install / test / lint / build — из playbook стека сборки
(обычно [node.md](node.md)); здесь — целевой Baseline и канал guidance.

## Целевой Baseline

`{{BASELINE_TARGET}}` — целевой Baseline проекта: уровень поддержки платформы,
на который ориентируется проект.

- Значение задаёт потребитель при установке контура; без него применяется Baseline
  по умолчанию текущего набора MWG.
- Допустимые значения (статусы Baseline): `Limited availability`, `Newly available`,
  `Widely available`; любое другое значение установщик отклоняет.
- Инвариант: каждый guidance-ответ адресует ровно один разрешённый Baseline.
- Не выдумывай Baseline: значение берётся из конфигурации проекта.

## Guidance (Modern Web Guidance)

Канонический источник рекомендаций — Modern Web Guidance (MWG):
`https://developer.chrome.com/docs/modern-web-guidance`.

- Kit не дублирует каталог MWG: знание остаётся в каноническом источнике.
- WHEN задача запрашивает guidance, обращайся к каноническому источнику и указывай
  целевой Baseline.
- IF источник недоступен — сообщи об ошибке с указанием источника.

## Advisory: legacy-практики

`web-legacy-scan` — read-only advisory-инструмент kit: находит legacy-практики
в web-коде по списку legacy-признаков.

```bash
python3 {{NEUTRAL_ROOT}}/tools/web-legacy-scan.py --repo .
python3 {{NEUTRAL_ROOT}}/tools/web-legacy-scan.py --repo . --path src --json
```

- Advisory: сообщает о legacy-практиках и **не** блокирует сборку (код `0`).
- WHEN артефакт не читается, результат помечается как `inconclusive` и работа продолжается.

## Заметки

- Команды сборки не дублируй здесь — они в playbook стека сборки (node.md и т.п.).
