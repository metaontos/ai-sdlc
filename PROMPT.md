# Промпт для нового чата

Скопируй блок ниже в новый чат TRAE, **открытый в целевом репозитории**, и подставь
абсолютный путь к репозиторию в строку `Целевой репозиторий`.

---

```text
Внедри AI-SDLC (TRAE Rules + Archcore + Praxis) в этот проект.

Kit процесса лежит здесь:
/Users/aleksandrelizarov/Documents/ai-sdlc

Целевой репозиторий: <ABSOLUTE_PATH_TO_REPO>

Что сделать:
1. Прочитай /Users/aleksandrelizarov/Documents/ai-sdlc/ONBOARDING.md
   и следуй ему как runbook — он главный.
2. Прочитай /Users/aleksandrelizarov/Documents/ai-sdlc/METHODOLOGY.md,
   чтобы понимать процесс (слои, workflow, gates, фазы).
3. Выполни preflight и recon из ONBOARDING.md, покажи мне найденные параметры
   (PROJECT_NAME, DOC_ROOT, стеки, существующие .trae/*) и подожди подтверждения.
4. Примени контур через bootstrap.sh (сначала --dry-run, покажи план), затем
   инициализируй Archcore (`archcore init`) и верифицируй по CHECKLIST.md.

Ограничения:
- Не выполняй commit / push / merge / PR / deploy без моего явного разрешения.
- Не читай .env и файлы с секретами.
- Не трогай существующие .trae/skills/, .trae/specs/, .trae/documents/.
```

---

Если kit лежит в другом месте, поменяй путь в обеих строках (`ONBOARDING.md` и
`METHODOLOGY.md`). Промпт не содержит секретов и путей за пределами kit и целевого репо.
