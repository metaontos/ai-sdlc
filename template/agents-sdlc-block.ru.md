<!-- ai-sdlc-toolkit:start -->
## AI-SDLC (управляемый блок)

> Блок управляется kit `ai-sdlc` (хост: **{{HOST}}**). Правь шаблон в
> `ai-sdlc/template/agents-sdlc-block.md`, затем прогони `bootstrap.sh`.
> Ручные правки внутри блока будут перезаписаны.

### Язык работы

- Объяснения, планы и отчёты — на русском. Идентификаторы кода, пути, команды,
  schema keys, API/event names и commit messages — на английском.
- Не переводи искусственно устоявшиеся термины и contract literals.

### Источник истины

Перед изменением кода изучи по порядку:

1. `.archcore/` — канонические спецификации, ADR, правила и планы для **новых** изменений.
   Чтение и запись — только через MCP-инструменты Archcore.
   Исключения для raw read-only: заданная спека Goldfish-персоны и файловый
   `sdd_audit.py` в выбранных корнях; любые записи всё равно только через MCP.
2. `{{DOC_ROOT}}` — каноническая документация проекта (locus).
   Читай и правь как есть; **не дублируй** требования между `.archcore/` и ней.
3. Корневой файл инструкций (`AGENTS.md`/`CLAUDE.md`/`GEMINI.md`) и локальные
   правила — инженерные правила репозитория.
4. `README.md` — команды запуска и проверки.
5. Существующие тесты и публичные контракты.
6. `graphify-out/graph.json` — структурная карта кода (Graphify MCP или CLI), если собран.

Если документы противоречат коду — не разрешай противоречие самостоятельно:
опиши его и запроси решение пользователя.

### MCP tools

- **Archcore** (канонические документы): `init_project`, `list_documents`, `get_document`,
  `search_documents`, `create_document`, `update_document`, `remove_document`,
  `add_relation`, `remove_relation`, `list_relations`, `install_host_config`.
  Все изменения `.archcore/` — только через MCP, не через прямой file-write.
  Новая запись создаётся как `draft`; статус `accepted` — после подтверждения пользователя.
- **Graphify** (структурная карта; Фаза 2): `query_graph`, `get_node`, `get_neighbors`,
  `get_community`, `god_nodes`, `graph_stats`, `shortest_path`.
  CLI-эквиваленты: `graphify query`, `graphify path`, `graphify explain`.
- **Archify** (визуализация; Фаза 2): skill, запуск через Node.js CLI (`finalize`, `compare`).

### Обязательное планирование

До изменения более одного файла:

1. Сформулируй цель и Definition of Done.
2. Загрузи triage-процедуру адаптера хоста (`{{TRIAGE_SKILL}}`) и следуй ей;
   при `none` — используй шаги ниже.
3. Объяви одной строкой: `scope=<x>, loading=<skills>`
   (добавь `topology=multi-module`, если изменение затрагивает несколько модулей).
4. Собери контекст под scope **одним вызовом** `python3 {{NEUTRAL_ROOT}}/tools/context-pack.py`
   и объяви `context: scope=<x>, sources=[...], graph=on|off`
   (правила — `{{NEUTRAL_ROOT}}/context/compilation.md`).
5. Для `standard`/`complex`: design → Goldfish-ревью спеки (skill `egm-review`) →
   утверждение спецификации → plan → утверждение плана → tdd/debug → **convergence** →
   review → ship. Для `trivial`/`small`: сразу к tdd.

### Пакет спецификации, трассируемость, доказательства

- Работа оформляется как пакет: `{{NEUTRAL_ROOT}}/spec-package/` (состав, жизненный цикл,
  шаблон `SPEC.tmpl.md`). Статус: `draft → review → approved → implemented → verified → superseded`.
- Связи типизированы (`satisfies`/`implements`/`verifies`/…): `{{NEUTRAL_ROOT}}/spec-package/traceability.md`.
- Завершение подтверждается evidence bundle, не утверждением: `{{NEUTRAL_ROOT}}/spec-package/evidence-bundle.md`.
- Orphan-детект: `python3 {{NEUTRAL_ROOT}}/tools/sdd_audit.py --repo . --trace`
  (авто-корни включают `doc_root` из `{{NEUTRAL_ROOT}}/manifest.json`; для каталога вне
  авто-детекта — `--docs-root <путь>`).

### Goldfish-ревью (design gate)

- Перед утверждением спецификации для `standard`/`complex` запусти skill `egm-review`:
  рой read-only субагентов-персон (`{{NEUTRAL_ROOT}}/agents/egm-*.md`) с нулевым контекстом.
- Субагенты читают только заданный файл спеки (ограниченное raw-чтение read-only);
  **пишет** отчёт в `.archcore/` только этот агент через Archcore MCP.
- `BLOCK` закрываются до перехода к плану; при отсутствии инструмента субагентов — стоп.
- Разграничение: `egm-review` — пре-код (спека); процедура `{{REVIEW_SKILL}}` адаптера хоста
  (при `none` — встроенная) — пост-код (перед merge), см. `{{RULES_DIR}}/sdlc-gates.md`.

### Read-only инструменты контура

Поставляются в `{{NEUTRAL_ROOT}}/tools/` (python3 stdlib; read-only, кроме явного
`debt-ratchet.py --write-budget`):

- `context-pack.py` — сборка контекста под scope (шаг 4 планирования).
- `review-risk.py` — маршрут/скоринг изменений перед review (`--base <ref>`; без базы — рабочее дерево).
- `sdd_audit.py` — трассируемость/метрики и orphan-детект.
- `toolkit-drift.py` / `docs-lint.py` / `debt-ratchet.py` — drift, ссылки/токены, долг (CI gate).
- `skill-index.py` — индекс/рекомендации скиллов (advisory).
- `web-legacy-scan.py` — advisory-скан legacy-практик web-стека.

### Routing документов (границы SDLC)

- `design`/`plan` создают спецификацию и план через Archcore MCP (`create_document`)
  в `.archcore/`. **Не** использовать `docs/staging/specs/` и `docs/staging/plans/`.
- `archive`/`ship` **не удаляют** документы `.archcore/`; они актуализируют их через
  MCP (`update_document`, статус `accepted`).

### Web-профиль (Baseline)

- Web-задачи идут через playbook `{{NEUTRAL_ROOT}}/playbooks/web.md`.
- Целевой Baseline проекта — `{{BASELINE_TARGET}}`; каждый guidance-ответ адресует ровно его.
- Канонический источник рекомендаций — Modern Web Guidance
  (`https://developer.chrome.com/docs/modern-web-guidance`); kit не дублирует каталог.
- Advisory-скан legacy-практик (read-only, **не** блокирует сборку):
  `python3 {{NEUTRAL_ROOT}}/tools/web-legacy-scan.py --repo .`.

### Разрешения, безопасность и секреты

- Никогда не выполняй `commit`, `push`, `merge`, PR или deploy без явного разрешения пользователя.
- Никогда не читай `.env` и другие файлы с секретами; не передавай секреты в промпты LLM.
- MCP-конфигурация и код не содержат секретов — только environment variables.
- Перед merge — security/privacy/licensing gate: `{{NEUTRAL_ROOT}}/spec-package/security-checklist.md`.
- Роль не выходит за полномочия своего контракта: `{{NEUTRAL_ROOT}}/contracts/README.md`.

### Синхронизация контура (`bootstrap.sh`)

- Повторный прогон запускай с **явным** `--doc-root` (locus этого проекта: {{DOC_ROOT}}).
  Если здесь `<не задан>` — DOC_ROOT не задан; укажи `--doc-root <путь>` при повторном
  прогоне. Авто-детект выбирает первый существующий каталог из списка адаптера хоста и может
  переписать locus в `{{RULES_DIR}}/sdlc-core.md`, `{{NEUTRAL_ROOT}}/spec-package/SPEC.tmpl.md`
  и этом managed-блоке — это ложный дрейф, а не обновление контура.
- Перед `apply` сверь вывод `--dry-run`: `updated` для `sdlc-core.md`, `SPEC.tmpl.md` или
  управляемого блока файла инструкций почти всегда означает несовпадение `DOC_ROOT`,
  а не реальный апдейт.
- Существующий CI-workflow в `.github/workflows/` bootstrap сохраняет (`preserved`) и не
  перезаписывает шаблоном-заглушкой; расхождение с `template/ci/*.tmpl` — не дрейф.

### Команды

- Read-only проверки по playbooks (`{{NEUTRAL_ROOT}}/playbooks/`), `git status`, `git diff`,
  `git log` — без подтверждения.
- Требует явного подтверждения: `git commit`, `git push`, `git merge`, `gh pr create`,
  `docker build/push/prune`, `git push --force`, `git reset --hard`, `git clean -fd`, `rm -rf`.
<!-- ai-sdlc-toolkit:end -->
