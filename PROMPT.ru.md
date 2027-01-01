[English](PROMPT.md) | **Русский**

# Промпт для нового чата

Скопируй блок ниже в новый чат хост-агента, **открытый в целевом репозитории**, и подставь
абсолютный путь к репозиторию в строку `Целевой репозиторий`.

---

```text
Внедри AI-SDLC (правила хост-агента + Archcore) в этот проект.

Kit процесса лежит здесь:
<PATH_TO_AI_SDLC>

Целевой репозиторий: <ABSOLUTE_PATH_TO_REPO>

Что сделать:
1. Прочитай <PATH_TO_AI_SDLC>/ONBOARDING.ru.md
   и следуй ему как runbook — он главный.
2. Прочитай <PATH_TO_AI_SDLC>/METHODOLOGY.ru.md,
   чтобы понимать процесс (слои, workflow, gates, фазы).
3. Выполни preflight и recon из ONBOARDING.ru.md, покажи мне найденные параметры
   (PROJECT_NAME, DOC_ROOT, стеки, существующий контур хоста) и подожди подтверждения.
4. Примени контур через bootstrap.sh (сначала --dry-run, покажи план), затем
   инициализируй Archcore (`archcore init`) и верифицируй по CHECKLIST.ru.md.
   Хост по умолчанию — trae; при необходимости укажи `--host <NAME>` (см. template/hosts/).
   Для небольшого проекта с одним владельцем предложи `--mode lite` (см. ONBOARDING.ru.md);
   режим выбираю я.
   Прочие опциональные флаги: `--profile NAME`, `--doc-root PATH`, `--baseline-target BL`,
   `--project-name NAME`, `--no-backup` (не сохранять бэкап состояния A).

Ограничения:
- Не выполняй commit / push / merge / PR / deploy без моего явного разрешения.
- Не читай .env и файлы с секретами.
- Не трогай пользовательские skills/specs/documents; исключение — toolkit-managed
  <SKILLS_DIR>/egm-review/SKILL.md, он обновляется из kit.
```

---

Замени `<PATH_TO_AI_SDLC>` на реальный путь к kit во всех вхождениях. Промпт не
содержит секретов и путей за пределами kit и целевого репо.
