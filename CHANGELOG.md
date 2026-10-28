# Changelog

Формат: [Keep a Changelog](https://keepachangelog.com/ru/1.1.0/).
Версионирование: [SemVer](https://semver.org/lang/ru/).

## [Unreleased]

### Added

- Переносимый kit внедрения AI-SDLC: `bootstrap.sh`, шаблоны TRAE-правил,
  managed-блок `AGENTS.md`, шаблон `.trae/mcp.json`.
- Polyglot-плейбуки (`python`, `node`, `ios`, `android`, `kotlin-jvm`).
- Шаблоны CI и branch protection.
- TRAE-skill `ai-sdlc-bootstrap`.
- Методичка, runbook онбординга, готовый промпт, чек-лист приёмки и baseline-решения.
- **Goldfish-слой (design gate):** TRAE-skill `egm-review` — пре-код дизайн-ревью
  драфта спецификации роем изолированных read-only субагентов-персон. Четыре
  personas: `egm-zoom-out`, `egm-comprehension`, `egm-critic`, `egm-readiness`.
  Кладутся в `<repo>/.trae/ai-sdlc/agents/`. Порядок ревью — skill в
  `<repo>/.trae/skills/egm-review/`.
- Профильный механизм `bootstrap.sh --profile NAME`: наложение правил из
  `template/profiles/<NAME>/rules/*.md`, значения по умолчанию `DOC_ROOT_DEFAULT`
  и `RUN_GRAPHIFY_INSTALL` из `profile.conf`, fail-first при неизвестном профиле.
- Профиль `algoinsight` (семейство TheALGOinsight: bricks/prediction/engine):
  locus `docs/spec/<slug>/README.md`, `topology=multi-module` для нескольких
  репозиториев, авто-`graphify install`.

### Changed

- Обязательный workflow пополнен design gate: `design → Goldfish-ревью →
  утверждение спецификации → plan → ...` (`sdlc-core.md`, `agents-sdlc-block.md`,
  `METHODOLOGY.md`). В `sdlc-gates.md` gate-точек стало пять.
- Разграничены `egm-review` (пре-код, по спеке) и `praxis:review` (пост-код, по диффу).

### Removed

- Kit `algoinsight-sdlc` консолидирован в `ai-sdlc`; его специфика перенесена в
  профиль `--profile algoinsight`.
