**English** | [Русский](CHANGELOG.ru.md)

# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versioning:
[SemVer](https://semver.org/).

## [Unreleased]

## [0.2.0] - 2027-01-01

### Added

- **`lite` mode (experimental).** `bootstrap.sh --mode full|lite`: `lite` installs one process
  rule and a short managed block for small, single-owner projects. The installer records the
  mode in the `mode` field of `manifest.json`. Switching modes works in either direction and
  removes only unchanged files. The contents of a `full` installation are unchanged. The
  installer now refuses to proceed if a user-owned `ai-sdlc-lite.md` is present alongside a
  `full` installation. See `D-k47`.
- **Open-source infrastructure.** MIT license (`LICENSE`); `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`
  (Contributor Covenant 2.1), `SECURITY.md`; issue templates (`.github/ISSUE_TEMPLATE/`), PR form
  (`.github/PULL_REQUEST_TEMPLATE.md`); CI workflow `.github/workflows/ci.yml` (the `gates` job
  runs `make test` and `make lint`); and release automation (`.github/release.yml` and
  `.github/workflows/release.yml`). A `vX.Y.Z` tag triggers a release after checking `VERSION`,
  with notes from this changelog. The README adds badges and a "How to contribute" section.
  See `D-k46`.
- **Documented boundary: external generative UI.** A reference
  `docs/reference/open-intelligent-ui.md` records why the generative-UI runtime
  `wzc520pyfm/open-intelligent-ui` is not wired into the harness, what it would break, and how to
  use it pointwise at the project level. See `D-k48`.
- **Bilingual installed content.** The files shipped from `template/` are English by default:
  `bootstrap.sh` installs `NAME.md` and the Russian source travels with the kit as `NAME.ru.md`.
  Pages that carry a language switcher (playbooks, personas, spec-package, contracts, context,
  metrics, hosts, tools) install their Russian twin next to the English one; rules, `SKILL.md`,
  `SPEC.tmpl.md`, and the instruction blocks are installed in English only, with the Russian
  source kept next to the English file or, when it must not be installed, under `_ru/`. Installer
  output stays in Russian.

## [0.1.0] - 2026-11-30

### Added

- Installer and auditor regression tests (`make test`), without third-party Python dependencies.
- Portable AI-SDLC implementation kit: `bootstrap.sh`, TRAE rule templates, managed block
  `AGENTS.md`, template `.trae/mcp.json`.
- Polyglot playbooks (`python`, `node`, `ios`, `android`, `kotlin-jvm`).
- CI and branch protection templates.
- TRAE skill `ai-sdlc-bootstrap`.
- Process handbook, onboarding runbook, ready-to-use prompt, acceptance checklist, and
  baseline decisions.
- **Goldfish layer (design gate):** the `egm-review` skill runs a pre-code review of the draft
  specification using four isolated, read-only personas: `egm-zoom-out`, `egm-comprehension`,
  `egm-critic`, and `egm-readiness`. The personas live in `{{NEUTRAL_ROOT}}/agents/`.
  The skill in `{{SKILLS_DIR}}/egm-review/` defines the review procedure.
- Profile mechanism `bootstrap.sh --profile NAME`: overlay rules from
  `template/profiles/<NAME>/rules/*.md`, default values `DOC_ROOT_DEFAULT` and
  `RUN_GRAPHIFY_INSTALL` from `profile.conf`, fail-first if profile is unknown.
- Profile `algoinsight` (TheALGOinsight family: bricks/prediction/engine): locus
  `docs/spec/<slug>/README.md`, `topology=multi-module` for multiple repositories, auto-`graphify
  install`.
- **Agent-agnostic host layer:** host contract (6 capabilities) and
  `template/hosts/<NAME>/host.conf` adapters; registry `hosts.conf`; flag `bootstrap.sh --host
  NAME` (`trae` by default; `codex`/`opencode`/`pi` - status `verify`). The canonical content is
  placed in the neutral root (`HOST_NEUTRAL_ROOT`); rules are addressed via tokens
  `{{NEUTRAL_ROOT}}`/`{{RULES_DIR}}`/`{{SKILLS_DIR}}`.
- **Canonical specification package** (`template/spec-package/`): artifact composition
  (`SPEC`/`PLAN`/`DESIGN`/`RESEARCH`/`EVIDENCE`/`TRACE`), status scale `draft → review → approved →
  implemented → verified → superseded` (+ `rejected`), template `SPEC.tmpl.md`, stage
  **Convergence**.
- **Traceability** (`spec-package/traceability.md`): typed connections
  (`satisfies`/`refines`/`implements`/`verifies`/…), matrix, orphan detector, blast radius.
- **Evidence bundle** (`spec-package/evidence-bundle.md`): a single evidence artifact at the gate,
  “verifier’s check”.
- **Security/privacy/licensing checklist** (`spec-package/security-checklist.md`).
- **Observation loop** (`spec-package/observation-loop.md`): `delivery → observe → feedback →
  drift` (spec-drift / observation-drift / temporal-drift).
- **Role and subagent contracts** (`template/contracts/`):
  input/output/reads/writes/may/must-not/failure + planes.
- **Compiling context** (`template/context/compilation.md`): building context by scope.
- **SDD metrics** (`template/metrics/sdd-metrics.md`) and read-only tool
  `template/tools/sdd_audit.py` (`--trace`/`--metrics`/`--json`); target `make audit REPO=...`.
- **Integration of Modern Web Guidance (MWG)** for web development: playbook
  `template/playbooks/web.md` (entry point of web tasks, guidance channel to the canonical source),
  token `{{BASELINE_TARGET}}` (flag `--baseline-target`, default `Widely available`), advisory tool
  `template/tools/web-legacy-scan.py` (read-only scan of legacy practice) and Baseline binding in
  managed block `AGENTS.md` and `rules/sdlc-core.md`. Coverage - `tests/test_round8_audit.py`.
- **Portable to non-TRAE hosts** (audit A08, section 4): `claude` (`CLAUDE.md`), `gemini`
  (`GEMINI.md`) and `generic` adapters; MCP mode `merge-toml` (project TOML configs); adapter keys
  `HOST_AGENTS_FILE`, `HOST_RULE_FRONTMATTER`, `HOST_DOC_ROOT_CANDIDATES`; registry `HOSTS="trae
  codex opencode pi claude gemini generic"`.
- **External audit prompt** (`AUDIT-PROMPT.md`): a self-contained block for Claude, ChatGPT and
  Gemini - what to read, what checks to run in the sandbox, verified core invariants, the
  requirement to evaluate the versatility of the kit for different development agents (TRAE, Codex,
  Claude Code, opencode, Gemini, PI) and a single report format (`BLOCK`/`FIX`/`NIT`, severity,
  reproduction, recommendation).
- **Drift check of managed content** (D-k36): `bootstrap.sh` writes the deterministic registry
  `{{NEUTRAL_ROOT}}/manifest.json` (SHA-256 at the time of installation; types `copy` and
  `managed-block`), and the read-only tool `template/tools/toolkit-drift.py` compares the actual
  contents with it (`ok`/`drift`/`missing`/`missing-block` + advisory `untracked`). The comparison
  is made with the installed content, and not with a re-render, so changing `DOC_ROOT` does not
  give false drift. Code `0` - advisory, `1` - with `--strict` and drift, `2` -
  argument/environment error; target `make drift REPO=...`. Coverage:
  `tests/test_round11_drift.py`.
- **Ratchet of structural debt** (D-k37): read-only tool `template/tools/debt-ratchet.py` counts
  two aggregates (`oversized-file` - number of sources longer than the row threshold; `debt-marker`
  - number of labels `TODO`/`FIXME`/`HACK`/`XXX`) and compares with the stored budget
  `{{NEUTRAL_ROOT}}/debt-budget.json`. Growth in excess of the budget blocks the gate at `--strict`
  (code `1`); explicit `--write-budget` atomically writes the budget and takes `min` with the
  current one, so the level can **only decrease**. Code `0` - advisory, `2` - argument/environment
  error; target `make debt REPO=...`. Coverage: `tests/test_round12_debt.py`.
- **Canonical documentation lint** (D-k38): read-only tool `template/tools/docs-lint.py` lints
  Markdown under the neutral root using four rules: `broken-link` (unresolvable local link),
  `unrendered-token` (a name from the `TOKENS` contract was left unrendered), `unknown-token` and
  `malformed-token` (single `{{`). Links are resolved from the file directory; lines in fence
  blocks are not scanned for links, tokens are scanned everywhere. Code `0` - advisory, `1` - for
  `--strict` and findings, `2` - argument/environment error; target `make docs-lint REPO=...`.
  Coverage: `tests/test_round13_docs_lint.py`.
- **Risk review classification** (D-k39): read-only tool `template/tools/review-risk.py` sorts
  changed files into levels `low`/`medium`/`high`/`critical` (taxonomy “consequences · coverage ·
  recovery · uncertainty · powers”) according to 13 path rules and 3 content rules (according to
  added diff lines). A file takes the highest level of its matching signals; diff size does not
  determine risk. The change set is taken from `git diff --name-status -M BASE` (or
  explicit `--path`). Code `0` - advisory, `1` - when `--strict` and the threshold is reached
  `--fail-on`, `2` - argument/environment error; target `make risk REPO=...`. Coverage:
  `tests/test_round14_risk.py`.
- **Golden/differential host portability fixtures** (D-k40): reference layout of each registry host
  (`tests/fixtures/host-layout.json`, scheme `ai-sdlc.host-layout.v1`) and equivalence matrix
  (`tests/fixtures/host-equivalence.json`, scheme `ai-sdlc.host-equivalence.v1`). Differential
  invariants: the canonical set of managed artifacts is the same in composition for all hosts, and
  `rules/` lies in the neutral root if and only if `HOST_RULES_DIR` is a subdirectory of
  `HOST_NEUTRAL_ROOT`. Update - `AI_SDLC_UPDATE_FIXTURES=1 … -p 'test_round15_*.py'`. Coverage -
  `tests/test_round15_hosts_golden.py`.
- **Skills Index** (D-k41): read-only tool `template/tools/skill-index.py` displays a directory of
  skills from the file system (a skill is a directory with `SKILL.md`) and issues advisory
  recommendations `KEEP`/`REVIEW`/`MERGE_CANDIDATE`/`REMOVE_CANDIDATE` according to a fixed list of
  rules (frontmatter/description, oversized, external without a license, duplicates, stub). Code
  `0` - advisory, `1` - for `--strict` and non-`KEEP` recommendations, `2` - argument/environment
  error; target `make skills REPO=...`. Coverage: `tests/test_round16_skills.py`.
- **Single-call context assembly** (D-k42): read-only tool `template/tools/context-pack.py`
  collects explicitly specified sources into one block by scope
  (`trivial`/`small`/`standard`/`complex`/`debug`/`onboard`) with a fixed order of planes
  `knowledge`/`execution`/`verification`, markers `ai-sdlc-context` and commit line `context:
  scope=…, sources=[…], graph=on|off`. Plane outside scope and incomplete scope are rejected,
  exceeding the limit (262,144 bytes) - `CONTEXT_TOO_LARGE` (text is not truncated). Codes
  `0`/`1`/`2`/`3`/`4` (modeled on locus-ADR-012); target `make context REPO=... SCOPE=...`.
  Coverage: `tests/test_round17_context.py`.
- **Versioning kit** (A21): file `VERSION` (`0.1.0`) and schema 2 manifest with fields
  `kit_version`/`kit_commit`; Manifest artifacts are merged using the `host` key, so the joint
  installation of several hosts with a common neutral root does not overwrite records (A06).
- Documentation of the boundary with external memory layers: **Hindsight** (`hindsight.ai/oss`) is
  described as an external optional layer outside the core invariants -
  `template/hosts/README.md` (“External optional layers”) and `ONBOARDING.md` (“Outside the core
  scope”); solution - `D-k44`.
- Documentation of the border with external design skills: **UI UX Pro Max** (`uupm.cc`, MIT) is
  described as an external companion to the web playbook, outside the core invariants;
  `toolkit-drift`/`debt-ratchet`/`docs-lint` does not create interference; solution - `D-k45`.

### Changed

- The mandatory workflow now includes a design gate: `design → Goldfish review →
  specification approval → plan → ...` (`sdlc-core.md`, `agents-sdlc-block.md`,
  `METHODOLOGY.md`).
- `egm-review` (pre-code, by spec) and review-skill of the host agent (post-code, by diff) are
  differentiated.
- `METHODOLOGY.md` has been supplemented with sections “Profiles” (§11) and “Optional: Impeccable”
  (§12).
- `sdlc-gates.md` expanded to **nine** gate points (spec approval, convergence,
  security/privacy/licensing, observation); evidence bundle is required at
  design/implement/review/security/release.
- `bootstrap.sh` rewritten under `--host`: layout from `host.conf`, three MCP modes
  (`merge-json`/`write-file`/`none`), fail-first for an unknown host; canonical content
  (playbooks/agents/spec-package/contracts/context/metrics/hosts/tools) - to the neutral root.
- Rules (`sdlc-core.md`), managed block `AGENTS.md`, skill `egm-review` and profile `algoinsight`
  have been transferred to host-neutral tokens (`{{NEUTRAL_ROOT}}`, etc.).
- `Makefile` - new target `audit`; `README.md` - sections about `--host`, neutral root and new kit
  composition.
- SDD monograph moved `docs/reference/Spec-Driven Development  …md` →
  `docs/methodology/sdd-methodology.md` (clean name without spaces); README and `METHODOLOGY.md`
  have been cross-referenced, and `docs/reference/` is reserved for external materials (D-k24).
- The location of MCP templates has been unified: `template/mcp.json.tmpl` →
  `template/hosts/trae/mcp.json.tmpl` (the template is always inside the host directory).
  `bootstrap.sh` validates `HOST_MCP_TEMPLATE` **before** writing anything when `HOST_MCP_MODE != none`
  (D-k15).

### Removed

- Kit `algoinsight-sdlc` consolidated into `ai-sdlc`; its specificity has been transferred to the
  `--profile algoinsight` profile. Remote `TheALGOinsight/algoinsight-sdlc` archived.
- Removed temporary staging artifacts used to build the kit (`docs/staging/**`). The corresponding
  decisions are recorded in `DECISIONS.md` (D-k1..D-k24).
- Working audit reports (`audit-*.md`, 9 files: `audit-repeat/round3/round4/round5-2026-10-30.md`,
  `audit-external-gemini[-round2/round3]-2026-11-27.md`, `audit-self-2026-11-27/28.md`) are deleted
  as historical: kit does not refer to them (not in the “Composition” README, not used by code and
  tests), and the summary of rounds remains in this CHANGELOG and in the git history.

### Fixed

- Closed A01-A21 of the fifth external audit (2026-11-30, object `58f9a84`; 0 BLOCK / 13 FIX / 8
  NIT): file audit reads `doc_root` from `manifest.json` and rules pass `--docs-root {{DOC_ROOT}}`
  (A01); `review-risk.py` covers untracked files and compares to the empty tree in the absence of
  commits (A02), and reads paths without C-escaping (`core.quotePath=false`, `--name-status -z`)
  (A03); `debt-ratchet.py` takes the threshold `--max-lines` from the budget, rejects
  `--write-budget` with a different threshold and writes the budget atomically with the rights
  `0644` (A04/A05) - the read-only invariant is narrowed by the explicit exception of
  `--write-budget` in `AUDIT-PROMPT.md`/`README.md`/ `tools/README.md`; the manifest merges
  artifacts across the host (A06); six new tools are tied to workflow steps, Gate 5/8, CI template
  and runbooks/cheat-sheets/`AUDIT-PROMPT.md` (A07); `context-pack.py` rejects secret sources and
  proprietary tokens, supports `vague` scope and unified symlink policy (A08/A09); `--host generic
  --profile algoinsight` skips graphify without platform with warning (A10); adapters declare
  `HOST_TRIAGE_SKILL`/`HOST_REVIEW_SKILL` (A11); the regulatory spec kit received ID clauses
  (R-001…R-010, Q-001…Q-004) and a full trace (A12); docs↔code discrepancies resolved (`D-k39` – 12
  rules, `D-k41` – auto-root “entire repository”, `--graph` = code map) (A13); `docs-lint.py`
  parses `<…>`-targets and reference-style definitions, fence is closed with the same symbol (A14);
  a step for regenerating golden fixtures (A15) has been added to the instructions for adding a
  host; the runbook describes host-specific MCP activation - approving project-scope `archcore` in
  Claude Code, `opencode service stop`, restarting the gemini/codex session (A16); empty `DOC_ROOT`
  is rendered as `<не задан>`, non-existent path and backslashes are rejected (A17); error message
  does not blame unsent `--project-name` (A18); omission of TOML validation in Python < 3.11 is
  indicated by a warning (A19); `review-risk.py` heuristics have been clarified
  (`destructive-migration` - migration directories only, patch headers - after `diff --git`) (A20).
- Closed D01–D03 of the fourth external audit (2026-11-29): `web-legacy-scan.py` rejects `--path`
  entering the repository through an external symlink directory (D01); `graphify`-guard in
  `bootstrap.sh` limits host-specific branches (`.codex`/`.opencode`) to the current platform, so
  installing a second host to the same repository (`codex → trae`) is not falsely "skipped" (D02,
  covered by regression test); the `test_trace_type_in_meta_is_recognized` fixture no longer
  contains the `# Trace links` header, so the test actually tests the recognition of `type: trace`
  from `# Meta` (D03). Coverage: 154 tests.
- Closed C01–C05 of the third external audit (2026-11-27): `NoMcpHostTests.env_without_archcore` no
  longer depends on the `PATH` layout - with a shared directory `python3`/`git` and `archcore`, the
  necessary binaries are returned by the shim directory (C01); `web-legacy-scan.py` rejects the
  symlink path even when `--path` or its alias `--repo` is absolute, and finds the one-line `<script>var
  …;</script>` (C02); `graphify`-guard checks target installation artifacts instead of `grep` using
  the MCP config (C03); `parse_meta` prints file path in error and strips HTML comments only
  outside fenced examples (C04); The chronological inaccuracy of the test counter (C05) has been
  eliminated. Coverage: 153 tests.
- Closed B01–B08 of the second external audit (2026-11-27): mode `HOST_MCP_MODE=merge-toml`
  (`--host codex`) escapes TOML lines with a common helper, validates input and output TOML via
  stdlib `tomllib` (with degradation in Python < 3.11), matches managed markers only with whole
  lines and rejects the conflicting table `[mcp_servers.archcore]` and absorption of top-level keys
  - fail-first (B01); `apply_rule_frontmatter` for `claude` omits the empty `paths:` and applies to
  profile rules (B02); the `# Meta` parser cuts out entire HTML comments, does not swallow broken
  values and takes into account `type:` from `# Meta` (B04); `web-legacy-scan.py` checks symlinks
  on each `--path` prefix, scans JS/CSS in `.html`/`.htm` only within `<script>`/`<style>` and
  handles FIFOs consistently (B05); synchronized canonical spec `.archcore/web/` (status `accepted`, `#
  Meta`, `# Trace links`), `METHODOLOGY.md` (convergence, `merge-toml`, statuses), `CHECKLIST.md`,
  `ONBOARDING.md`, skill `ai-sdlc-bootstrap`, `DECISIONS.md` (updated D-k15/D-k16, added D-k35) and
  course (B06); the drift of `.gemini/settings.json.graphify-bak`, the literal `AGENTS.md` in the
  managed block and `HOST_DOC_ROOT_CANDIDATES` for `trae` (B07) have been eliminated; Archcore
  `draft`/`accepted`/`rejected` (B08) statuses have been clarified. Added
  `tests/test_round10_audit.py` regressions and `template/hosts/hosts.conf` dynamic reading in
  layout tests (B03). Coverage: 146 tests.
- Closed A01–A13 external audit (2026-11-27) and section 4 “universality for different agents”:
  refusal to HTML markers `<!-- -->` in token values (A01, BLOCK); uniform line splitting and
  failure on C1/Unicode delimiters (A02); validation of `--baseline-target` against a valid
  Baseline set with enumeration of values (A03); correspondence of contracts to real `archcore
  v0.15.9` - `id:`/`lifecycle:` in section `# Meta`, mandatory lowercase-kebab `filename`,
  connection aliases `depends_on`/`rel:*`, type `evidence`, list of 11 MCP tools (A04); single
  entry `sdlc-core.md` with `--profile` without false backup (A05); fail-first if the flag value is
  missing and strict check `--host` without regex interpretation (A06); `merge-json` does not
  overwrite non-list union key and rejects JSONC (A07); host-agnostic core and non-TRAE host
  adapters (A08); auditor portability via `.as_posix()` and POSIX environment requirement for
  `Makefile` (A09); synchronization of the order of stages (Convergence before
  Verification/Review), TRACE dictionary, table 9 gate and formulation `--doc-root` (A10); updating
  `DECISIONS.md` (D-k2/D-k29), MWG reference lists and course links (A11); accounting
  `scanned`/`inconclusive`, symlink policy `--path` and inline JS/CSS scanning in `.html` (A12);
  personal path → `<PATH_TO_AI_SDLC>`, `__pycache__/` to `.gitignore` (A13). Added
  `tests/test_round9_audit.py` regressions (128 tests in total).
- Discrepancies in this entry have been resolved (round 8): the contradiction about the number of
  gate points has been removed (`sdlc-gates.md` is nine, not “five”) and the Goldfish entry has
  been reduced to host-neutral tokens instead of trae-specific paths.
- F01–F03 of the next audit are closed: non-UTF-8 contents of managed files (`AGENTS.md`,
  `.gitignore`, generated rules, existing MCP config) give a clean fail-first failure without
  traceback and without partial records; the final `created/updated` plan is printed only after
  actual application, so failure does not leave false lines; the `{{DOC_ROOT}}` token gives a clean
  path - `locus:` in the specification template is no longer wrapped in markdown-backticks, and the
  rules/AGENTS prose retains the framing. Added 9 regressions (106 tests in total).
- Closed E01–E03 of the next audit: `--profile` is limited to one path component with mandatory
  `profile.conf` (the value `..` no longer picks up the base rules as profile ones and does not
  duplicate core invariants); `--doc-root` must be a relative path within the repository; The
  token contract is secured by a test - templates refer only to declared tokens. Added 8
  regressions (97 tests in total).
- Closed D01–D03 re-audit: `--with-ci` without a CI-workflow template gives a fail-first message
  instead of a traceback; `--doc-root`/`--project-name` with control characters (all C0 and
  `\x7f`), backtick or `{{…}}` are rejected before writing, without breaking the generated
  Markdown; bootstrap preserves line translations of existing files (CRLF remains CRLF). Template
  rendering has been switched to a single pass so that substituted values (repository path,
  archcore path) are not re-scanned as tokens. Added 11 regressions (89 tests in total).
- Closed C01-C03: installer and auditor reject FIFO/special files before opening; The parser
  distinguishes between opening and closing Markdown fences without turning the example into TRACE.
  Required kit resources are checked before scheduling, skipping package, skill, tools and personas
  no longer succeeds. Unicode delimiters are not removed before the fence check. Added 16
  regressions (78 tests in total).
- Closed B01–B05 of the following audit: failure with hardlink and damaged AGENTS tokens,
  idempotent user suffix, explicit diagnosis of documentation bypass errors and failure with nested
  symlink directories. Empty roots do not turn `documentation_commits` into a full history counter.
  Fixed skills exception in lab 01; 15 regressions were added (62 tests in total).
- Closed A01–A13 re-audit: installer prohibits symlinks in managed paths, including backup; the
  profile completes the core, the host registry is installed, the Graphify platform is selected
  by the adapter.
- The auditor diagnoses ID collisions, read/frontmatter errors and incorrect explicit roots with
  code `2` without partial reporting; correctly parses comments and quotes.
- Fixed training TRACE examples, typed branch protection request, actual name check `gates` and
  transition from fail-closed CI to customized workflow.
- Check dependencies, toolkit-managed file boundaries, read-only exceptions and definition of Lead
  time (`approved → verified`) have been agreed upon; added 28 re-audit tests (47 in total).
- The original `.sdlc-backup-A/` is no longer overwritten by reapplying it.
- `--with-ci` saves the configured workflow of the same name instead of replacing it with a
  template.
- The installer validates the plan before writing files; paths in MCP JSON/TOML are escaped.
- `make verify` and `make lint` return an error if the check fails.
- The TRACE file parser supports symbolic IDs, document requirement areas, and link deduplication;
  training examples are not included in the metrics.
- Without requirements completeness = `null`; The documentation commit counter is named
  `documentation_commits`, without replacing the documented Spec churn metric.
