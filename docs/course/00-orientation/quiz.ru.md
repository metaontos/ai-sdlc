[English](quiz.md) | **Русский**

# Самопроверка 00 — Ориентация

Шесть-восемь вопросов. Сначала ответь сам, затем сверься с разделом «Ответы».

## Вопросы

1. Чем **kit** отличается от **контура**?
   - A. Это синонимы
   - B. kit — репозиторий `ai-sdlc` с шаблонами; контур — правила и конфиги, применённые к репозиторию
   - C. kit — хост агента; контур — профиль
   - D. kit — только `bootstrap.sh`; контур — только `.archcore/`

2. Спецификация в AI-SDLC — это:
   - A. один файл `SPEC.md`
   - B. набор сообщений в чате
   - C. версионируемый пакет взаимосвязанных нормативных артефактов
   - D. комментарии в коде

3. Назови три вида дрейфа и дай им краткие определения.

4. Перечисли пять плоскостей модели AI-SDLC.

5. Восстанови порядок девяти стадий жизненного цикла AI-SDLC.
   (`Convergence`, `Intake`, `Verification`, `Planning`, `Discovery`, `Delivery & observation`,
   `Implementation`, `Specification`, `Architecture & design`.)

6. Какая стадия обязательна перед review/merge и в чём её суть?

7. Восстанови шкалу статусов пакета спецификации. Куда ведёт ветка отклонения?

8. Какие три равнозначных входа есть в kit? Что общего между ними?

## Ответы

1. **B.** *kit* — репозиторий с шаблонами и `bootstrap.sh`; *контур* — набор правил и
   конфигов, применённый к конкретному репозиторию. Правка `template/` влияет на контур
   только после повторного прогона bootstrap.

2. **C.** Спецификация — версионируемый **пакет** (`SPEC.md`, `PLAN.md`, `DESIGN.md`/ADR,
   `RESEARCH.md`, `EVIDENCE.md`, `TRACE`) с единым владельцем, жизненным циклом и
   доказательствами на гейт.

3. **spec-drift** — код разошёлся со спекой; **observation-drift** — наблюдаемое поведение
   разошлось с заявленным в спеке; **temporal-drift** — спека устарела со временем.
   Дрейф оформляется новым пакетом через MCP, а не «тихой» правкой кода.

4. **Knowledge, Orchestration, Execution, Verification, Delivery.**

5. `Intake → Discovery → Specification → Architecture & design → Planning →
   Implementation → Convergence → Verification → Delivery & observation`.

6. **Convergence.** Код и спецификация приводятся к взаимному соответствию до попадания
   в основную ветку: каждая клауза реализована или отложена с причиной, «кода вне спеки»
   нет, связи `TRACE` восстановлены, расхождения разрешены по правилу `code-wrong`/`spec-wrong`.

7. `draft → review → approved → implemented → verified → superseded`. Ветка отклонения
   ведёт в `rejected` (из `approved`/`implemented`/`verified`). Инструмент Archcore знает
   грубую шкалу `draft`/`accepted`/`rejected`; точный шаг фиксируется полем `lifecycle:`.

8. **Промпт** ([PROMPT.md](../../../PROMPT.ru.md)), **bootstrap.sh**, **TRAE-skill**
   `ai-sdlc-bootstrap`. Общее: все ведут к одному runbook — [ONBOARDING.md](../../../ONBOARDING.ru.md).
