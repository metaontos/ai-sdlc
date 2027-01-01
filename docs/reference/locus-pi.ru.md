[English](locus-pi.md) | **Русский**

# Референс: `locus-forge/locus-pi` (ранее запрошен как `locus-skills`)

Внешний референс-материал (уровень документации — D-k24). **Не часть kit** и не его
зависимость. Решение — D-k34.

**Проверка имени:** репозитория `locus-forge/locus-skills` **не существует** — GitHub API
отдаёт `404` (`GET https://api.github.com/repos/locus-forge/locus-skills`); поиск по
`locus-skills` даёт посторонние проекты. В организации `locus-forge` один публичный
репозиторий — `locus-pi`; он и анализировался. Есть зеркало `kroffske/locus-pi`, которое
отсылает к LocusForge как к актуальному источнику.

- Источник: <https://github.com/locus-forge/locus-pi> (MIT, TypeScript; создан 2026-09-22,
  последний push 2026-11-23, 0 звёзд, 4 открытых issue).
- Пакет: `@locus-forge/locus-pi`; Pi обнаруживает скиллы через `package.json#pi.skills`,
  внешние агенты получают управляемые симлинки.
- Состав: собственный DSL воркфлоу (`docs/workflows/dsl.md` и ещё ~18 документов — `running`,
  `evidence`, `budgets`, `inspection`, `replay`, `recovery-and-continuation`,
  `error-diagnostics`, `trust`), `examples/workflows/` (включая `post-code-review` с воркфлоу
  `boundaries` и `contracts`), `AGENTS.md`, `.locus-topology.toml`, CI, git-хуки.

## Четыре скилла `skills/`

| Скилл | Чем владеет |
|---|---|
| `locus-pi-workflow-create` | Обычный авторинг Pi-воркфлоу: создание/починка через компактный урок и сверку с точным источником; передача в запуск после ревью дизайна и проверки источника |
| `locus-pi-workflow-create-detailed` | Пошаговый авторинг и починка с проверками точного источника; детализация меняет объяснение, а не граф, автономию детей, маршрутизацию или авторизацию |
| `locus-pi-workflow-run` | Запуск, наблюдение и восстановление существующего воркфлоу, включая остановленный прогон, известный только по `run id`; проверка сохранённого evidence |
| `external-locus-pi` | Мост для внешних агентов: CLI `external-locus-pi` + `references/` для инспектируемой сессии |

## Почему не интегрируется

**Иной класс системы.** У kit — процессные артефакты и конвенции (спека, evidence, гейты,
роли), у `locus-pi` — исполняемый рантайм воркфлоу. Пересечение только категориальное
(«спека», «evidence», «budgets», «recovery»), по слоям — разное.

- Все скиллы предметно привязаны к чужому рантайму: нативный workflow-tool в Pi, npm-пакет,
  CLI `external-locus-pi`, JS/TS DSL, `.locus-topology.toml`. Их знание — как писать и
  запускать воркфлоу Locus Pi, а не как вести SDLC.
- Перенос означал бы зависимость ядра kit от Pi — нарушение инварианта host-agnostic
  (сейчас только `python3` stdlib).
- Дублированием это не является, поэтому и «заменять» в kit нечего.

## Что стоит взять как приёмы (не скиллы)

1. **Симлинки вместо копирования.** Источник — пакет, потребитель — ссылка: текст скилла не
   дрейфует. У kit `bootstrap.sh` копирует шаблоны в целевой репозиторий — осознанный выбор
   (контур самодостаточен без кита); контраст полезно держать в виду.
2. **Свежий контекст у дочерних агентов** («give each child the original Task and evidence;
   parent conversation is absent») — в kit это уже реализовано процессно: Goldfish/`egm-review`
   (D-k9) и параллельные сабагенты.
3. **Ограниченный JSON вместо свободного текста** (`schema` для результатов детей,
   `--format json`) — тот же курс, что в D-k33 (`artefact` в evidence bundle).
4. **Budgets / replay / recovery / inspection** — единственная тема, где опыт проекта
   потенциально ценен: у kit есть session ledger и observation loop, но нет бюджетов и
   воспроизведения прогона. Это проектирование нового слоя, а не интеграция скиллов.
5. **Trust-модель — как предупреждение, а не образец.** У них workflow JavaScript — доверенный
   код с полным доступом Node.js, не в песочнице, а `--approve` доверяет всему проекту. Kit
   устроен наоборот (read-only инструменты, approval gates); тащить это нельзя.

## См. также

- `DECISIONS.md` — D-k34 (решение), D-k32 (`agent-skills`), D-k33 (`open-code-review`).
- `docs/reference/agent-skills.md`, `docs/reference/open-code-review.md`.
