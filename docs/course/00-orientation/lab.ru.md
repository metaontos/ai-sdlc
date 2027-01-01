[English](lab.md) | **Русский**

# Лабораторная 00 — Recon целевого репозитория

## Цель

Создать песочницу-репозиторий и выполнить read-only recon — собрать факты о репозитории,
**ничего в нём не меняя**. Записать результат recon как структурированный вывод.

## Подготовка

- Kit доступен по абсолютному пути: `<PATH_TO_AI_SDLC>`.
- Установлен `git`.
- Прочитан [ONBOARDING.md](../../../ONBOARDING.ru.md), раздел «Шаг 1. Recon (только чтение)».

Переменные, используемые в шагах:

```bash
export SANDBOX=/tmp/ai-sdlc-sandbox
export KIT=<PATH_TO_AI_SDLC>
```

## Шаги

1. Создай песочницу как обычный git-репозиторий и наполни её так, чтобы recon было что
   находить (несколько стеков, DOC_ROOT, заготовка `.trae/`):

   ```bash
   rm -rf "$SANDBOX" && mkdir -p "$SANDBOX" && cd "$SANDBOX"
   git init -q
   printf '{\n  "name": "sandbox"\n}\n' > package.json
   mkdir -p docs/spec .trae/skills
   printf '# spec\n' > docs/spec/README.md
   printf '# AGENTS\n' > AGENTS.md
   git add -A && git commit -qm "init sandbox"
   ```

2. Зафиксируй редакцию ONBOARDING как источник процедуры recon (прочитай файл):

   ```bash
   sed -n '26,48p' "$KIT/ONBOARDING.md"
   ```

3. Определи стеки (recon, только чтение):

   ```bash
   ls -A "$SANDBOX"
   ls "$SANDBOX"/package.json "$SANDBOX"/pyproject.toml "$SANDBOX"/Package.swift 2>/dev/null
   ```

4. Определи `DOC_ROOT` — первый существующий из кандидатов адаптера хоста
   (`HOST_DOC_ROOT_CANDIDATES`; по умолчанию `docs/spec` → `docs`):

   ```bash
   for c in docs/spec docs; do
     [ -d "$SANDBOX/$c" ] && { echo "DOC_ROOT=$c"; break; }
   done
   ```

5. Проверь существующие `.trae/*` (их содержимое не трогаем):

   ```bash
   ls -A "$SANDBOX/.trae" 2>/dev/null
   ```

6. Проверь `AGENTS.md` на маркеры managed-блока и наличие CI/Archcore:

   ```bash
   grep -l "ai-sdlc-toolkit:start" "$SANDBOX/AGENTS.md" 2>/dev/null
   ls -A "$SANDBOX/.github/workflows" 2>/dev/null
   [ -d "$SANDBOX/.archcore" ] && echo "archcore: есть" || echo "archcore: нет"
   ```

7. Убедись, что recon ничего не изменил (git-статус пуст):

   ```bash
   git -C "$SANDBOX" status --porcelain
   ```

8. Запиши вывод recon в файл-отчёт внутри песочницы (единственная запись лабы; вне репо
   контура она допустима):

   ```bash
   cat > "$SANDBOX/RECON.md" <<EOF
   PROJECT_NAME: $(basename "$SANDBOX")
   REPO_PATH:    $SANDBOX
   DOC_ROOT:     docs/spec
   Стеки:        node (package.json)
   .trae/*:      есть (.trae/skills)
   AGENTS.md:    есть, без маркеров ai-sdlc-toolkit
   CI:           нет
   Archcore:     нет
   EOF
   cat "$SANDBOX/RECON.md"
   ```

## Ожидаемый результат

- Песочница `/tmp/ai-sdlc-sandbox` — рабочий git-репозиторий с одним коммитом.
- Ни один файл kit в процессе не изменён.
- Вывод recon фиксирует факты о стеках, `DOC_ROOT` (`docs/spec`), содержимом `.trae/*`,
  `AGENTS.md`, CI и Archcore.
- До шага 8 `git status --porcelain` пуст — recon read-only.

## Критерии готовности

- [ ] `git -C "$SANDBOX" rev-parse --is-inside-work-tree` возвращает `true`.
- [ ] `DOC_ROOT` определён как первый существующий кандидат (`docs/spec`).
- [ ] Задокументированы существующие `.trae/*` и их содержимое **не изменено**.
- [ ] Отсутствие маркеров `ai-sdlc-toolkit:start/end` в `AGENTS.md` зафиксировано.
- [ ] Вывод recon содержит все ключи: `PROJECT_NAME`, `REPO_PATH`, `DOC_ROOT`, стеки,
      `.trae/*`, `AGENTS.md`, `CI`, `Archcore`.
- [ ] На шаге 7 git-статус пуст (recon не порождает изменений).
- [ ] Никакие файлы kit не изменены.
