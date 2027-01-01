**English** | [Русский](DECISIONS.ru.md)

# Decisions: `ai-sdlc` core baseline

Date: 2026-10-19. Scope: `<PATH_TO_AI_SDLC>`. Source: the kit's build specification.
The staging artifact was removed, and its decisions are consolidated here.

## D-k1. Core positioning

`ai-sdlc` is the **reusable core** for process templates. `algoinsight-sdlc` remains a working
special case and **is not modified**. Extract and generalize the reusable parts. Do **not**
move `algoinsight`-specific details (MOEX timeframes, record models, or the three-repository
layout) into the core.

**Alternatives:** replace `algoinsight-sdlc`; make a wrapper over it. Rejected: would break the
already implemented harness bricks/prediction/engine.

> **Updated by D-k10 (2026-10-28).** The “core vs special case” division is recognized as a drift:
> the special case is consolidated into the core as the `algoinsight` profile. See D-k10/D-k11.

## D-k2. Project-agnostic through parameters + auto-detection

Target repo parameters: `PROJECT_NAME`, `REPO_PATH`, `DOC_ROOT`, `ARCHCORE_BIN`. `bootstrap.sh`
accepts them with flags; unspecified ones are calculated by auto-detect:

```text
PROJECT_NAME  <- basename of the repository
DOC_ROOT      <- first existing candidate from the host adapter
                 (HOST_DOC_ROOT_CANDIDATES; default: docs/spec, then docs),
                 otherwise the profile's DOC_ROOT_DEFAULT, or empty if unset
ARCHCORE_BIN  <- command -v archcore (required only when HOST_MCP_MODE≠none)
```

`DOC_ROOT` is substituted into rule templates as "existing canonical project documentation". If not
found, neutral wording without a specific path.

## D-k3. Installation: three equivalent entry points

1. `bootstrap.sh` installs the harness idempotently and is the primary mechanism.
2. `PROMPT.md` provides a ready-to-use prompt for a new chat.
3. The optional `ai-sdlc-bootstrap` TRAE skill runs from a slash command in `~/.trae/skills/`.

## D-k4. What bootstrap puts in the target repo

```text
<repo>/.trae/rules/sdlc-core.md        (alwaysApply)  new file
<repo>/.trae/rules/sdlc-gates.md       (conditional)  new file
<repo>/.trae/mcp.json                  merge/create the archcore server entry (absolute paths)
<repo>/AGENTS.md                       ai-sdlc-toolkit managed block (create/merge)
<repo>/.trae/ai-sdlc/playbooks/*.md    copy of the polyglot playbooks
<repo>/.trae/ai-sdlc/agents/egm-*.md   Goldfish review personas (read-only)
<repo>/.trae/skills/egm-review/SKILL.md  Goldfish review skill
<repo>/.gitignore                      .sdlc-backup-*/ entry
<repo>/.sdlc-backup-A/                 backup of affected files (state A)
```

With `--profile NAME`, the profile context (`template/profiles/<NAME>/rules/*.md`) is added to the
base rules and its settings are applied (see D-k11).

## D-k5. What bootstrap does NOT do

- Does not create `.archcore/` - this is a separate step `archcore init`.
- Does not affect existing `.trae/skills/` (except for updating toolkit-managed `egm-review/`),
  `.trae/specs/`, `.trae/documents/`.
- Does not install CI and branch protection - only templates in `template/ci/` (opt-in
  `--with-ci`).
- Doesn't do `commit`, `push`, `merge`, PR, deploy.
- Doesn't read or write secrets; The MCP config contains only env links and absolute paths.

## D-k6. Managed block AGENTS.md

Markers `<!-- ai-sdlc-toolkit:start -->` / `<!-- ai-sdlc-toolkit:end -->` - idempotent replacement
of content between markers; if absent, add to the end. Manual edits inside the block are
overwritten (this is stated in the block itself).

## D-k7. Easy always-apply rules, hard rules - separately

We keep `sdlc-core.md` (alwaysApply) compact: hierarchy of sources of truth, mandatory workflow,
approval gates, secrets. Stack checking commands are sent to **playbooks**
(`template/playbooks/{python,node,ios,android,kotlin-jvm}.md`) and copied to the repo; gates - in
`sdlc-gates.md` (conditional).

## D-k8. Versioning

The `ai-sdlc` repository is versioned in the private GitHub-remote `metaontos/ai-sdlc`. Commits and
pushes are made only with the explicit permission of the user.

## D-k9. Goldfish layer (design gate) - port of the unique part of the EGM

The kit implements only the **distinctive** part of the Elephant-Goldfish Model (Google):
pre-code specification review by a group of read-only subagents with defined personas.
It does **not** port the full EGM: `brainstorm` and `draft` overlap with Praxis `design` and
`plan` and with Graphify, and `plugin install` does not support TRAE.

Components: the `egm-review` skill (`.trae/skills/egm-review/SKILL.md`) and four personas
(`.trae/ai-sdlc/agents/egm-{zoom-out,comprehension,critic,readiness}.md`). Gate is built into
`sdlc-gates.md` (design gate, before plan gate) and mandatory workflow.

**Technical limitation:** TRAE subagents cannot access Archcore MCP, so they only read the
specified raw file under `.archcore/**`. Only the Elephant agent writes the report to
`.archcore/`, using MCP `create_document`. D-k25 records a separate, narrow exception for
the file auditor.

**Borders:** `egm-review` - pre-code (spec); review-skill of the host agent - post-code (before
merge).

**Failure behavior:** stop if the subagent tool, spec file, or personas are missing.
Do not substitute reasoning in the shared context for an isolated review.

## D-k10. Consolidation: single kit `ai-sdlc`

`algoinsight-sdlc` **retired**: its contents were ~85% identical to the core (same model, same
installation goals, same `sdlc-gates.md`; `project-rules.md` differed only in the locus/glossary
line). The sole owner of the templates is `ai-sdlc`.

This **replaces** D-k1 in the "`algoinsight-sdlc` is not modified" part: the special case is
carried into the core by the profile (D-k11). The `algoinsight-sdlc` repository is deleted after
verification of the rollout using three algoinsight repo.

**Done (2026-10-28):** unique Phase 2 artifacts have been moved to this repository; local clone
`algoinsight-sdlc` deleted. A complete backup of all links (including the orphan branch
`chore/ai-sdlc-phase2`) - `~/Documents/algoinsight-sdlc-final.bundle`. **Updated (2026-10-30):**
staging build artifacts (`docs/staging/**`, including postponed Phase 2) have been removed as
temporary; their solutions are recorded in `DECISIONS.md` and `CHANGELOG.md`. **Archived
(2026-10-28):** GitHub-remote `TheALGOinsight/algoinsight-sdlc` moved to read-only (archived); the
kit's repository at the time was the private `metaontos/ai-sdlc`.

**Alternative:** keeping two kits - rejected: inevitable drift of patterns and rules.

## D-k11. Profile `algoinsight` instead of the second kit

The specificity of the algoinsight family is expressed by the `template/profiles/algoinsight/`
profile, which is activated by the `bootstrap.sh --profile algoinsight` flag:

- `profile.conf` - settings: `DOC_ROOT_DEFAULT=docs`, `RUN_GRAPHIFY_INSTALL=1`;
- `rules/sdlc-core.md` - additional context (locus `docs/README.md → docs/spec/<slug>/`,
  `docs/glossary.md`, wording “several repositories”).

The core remains project-agnostic. The profile only adds an overlay. An unknown profile fails
before any writes to the target repository.

## D-k12. Port algoinsight solutions to the core

From `algoinsight-sdlc` the following are transferred to the core as profile knowledge:

- **Archify pin v3.2.0** and `ARCHIFY_UPDATE_CHECK_DISABLED=1` - the version is fixed by the skill
  release (globally), the update check is disabled so that the version does not drift.
- **CI without enforcement on GitHub Free** - neither branch protection nor rulesets (`403`) are
  available for private Free repos; `test` remains a mandatory check under the convention.
- **Sealed subset on required-check** (prediction) - the full suite is not sealed on a pure runner;
  exceptions are listed with a reason in the workflow, the debt is listed in the plan.

## D-k13. Rolling out and unifying the name of the rules

In all target repositories, the name of the always-apply rule is unified: `project-rules.md` →
`sdlc-core.md`. `algoinsight-prediction` - restoration of an incomplete harness (`.trae/rules/`,
`.trae/mcp.json`). `algoinsight-sdlc` has been taken out of service (archived).

## D-k14. Impeccable - optional UI review layer, not core

Pilot Impeccable (iOS `SettingsView`, 2026-10-29) confirmed the applicability of `audit → harden →
adapt → clarify` procedures, but not the advantage over Praxis/Archcore and not the payback of the
ceremony. Solution: Impeccable - **optional** checklist for reviewing custom UI surfaces
(iOS/Android) before merging; the core remains Praxis (process) and Archcore (requirements). See
§12 `METHODOLOGY.md`.

**Boundaries:** UI only - not backend, BLE, calculations and managers. Competing
`PRODUCT.md`/`DESIGN.md`, hooks and global installation are not introduced. Without a real
visual/runtime-gate (screenshots, VoiceOver, Dynamic Type) the value is considered zero.

## D-k15. agent-agnostic layer: host contract + adapters

The core of the process should not depend on the agent. An explicit layer `template/hosts/` has
been introduced:

- **host contract** - six capabilities (constant instructions, procedures, MCP/tools, isolated
  subagents, hooks, CI/CD) with a mandatory mark;
- **adapter** `template/hosts/<NAME>/host.conf` (`KEY=VALUE`) specifies the neutral root,
  rules/skill directories, MCP config path and mode, support for subagents/hooks. The MCP config
  template is located **inside the host directory** (`HOST_MCP_TEMPLATE` - path relative to
  `template/`, eg `hosts/trae/mcp.json.tmpl`); absence of a pattern with `HOST_MCP_MODE != none` -
  **fail-first** before recording;
- `bootstrap.sh --host NAME` (default `trae`) selects an adapter; registry `hosts.conf`; unknown
  host - **fail-first** before recording.

Adapters: `trae` (`HOST_STATUS=reference`, `.trae/*`), `codex`, `opencode`, `pi`, `claude`,
`gemini`, `generic` (status `verify` - the layout is checked with the host dock). MCP config modes:
`merge-json`, `merge-toml`, `write-file`, `none`. Adapter keys `HOST_AGENTS_FILE` (instruction file
name), `HOST_RULE_FRONTMATTER` (frontmatter rules format) and `HOST_DOC_ROOT_CANDIDATES`
(`DOC_ROOT` candidates) specify the host-specific layout. The rules are placed in a common source
and are addressed through the `{{NEUTRAL_ROOT}}`/`{{RULES_DIR}}`/`{{SKILLS_DIR}}` token, so
`sdlc-core.md`/`sdlc-gates.md` do not contain host-specific paths.

**Alternative:** one kit per agent - rejected (pattern drift). The full model is in
`template/hosts/README.md`.

## D-k16. Canonical specification package and life cycle

The specification is a versioned **package** of artifacts (`SPEC`/`PLAN`/`DESIGN`/`RESEARCH`/
`EVIDENCE`/`TRACE`), not a single document. The status scale has been expanded from
`draft/accepted` to `draft → review → approved → implemented → verified → superseded` (+
`rejected`).

**Coding:** Archcore MCP (`create_document.status.enum`) operates with a rough scale
`draft`/`accepted`/`rejected`; the exact step is recorded by the `lifecycle:` field in the `# Meta`
section of the document body and in `TRACE`. So the scale does not depend on the capabilities of
the host. Artifacts - `template/spec-package/`, template - `SPEC.tmpl.md`.

## D-k17. The Convergence stage is a clear step before review/merge

Convergence has been moved from implicit to **mandatory gate** between the implementation and
review: the code and specification are reduced to mutual correspondence
(`code-wrong`/`spec-wrong`), each clause is implemented or postponed with a reason, there are no
orphaned trace links, the status is raised to `implemented`. The result is an entry in the evidence
bundle. Silent dissent is not allowed.

## D-k18. Typed trace relationships and orphan detection

Traceability links are typed: `satisfies`, `refines`, `implements`, `verifies`, `derives-from`,
`depends-on`, `mitigates`, `supersedes`. Traceability matrix and orphan detection (requirement
without implementation / implementation without requirement) - in
`template/spec-package/traceability.md`. Orphans do not block merges themselves, but each is either
closed or explained in the evidence bundle; blast radius is used to evaluate the impact.

## D-k19. Evidence bundle - a single artifact of evidence on the gate

A single evidence artifact has been introduced (tests, logs, screenshots, CI-run) at
design/implement/review/security/release, stored in `.archcore/` (`process/evidence`) via MCP.
Evidence is accepted only if it is verifiable and reproducible (“verifier’s verification”). Format
- `template/spec-package/evidence-bundle.md`. Reason: gate without evidence is not gate.

## D-k20. Role and Subagent Contracts

The behavior of roles/subagents is formalized: `input`/`output`/`reads`/`writes`/`may`/`must-not`/
`failure behavior` + plane (Knowledge / Orchestration / Execution / Verification / Delivery).
Roles: `orchestrator`, `designer`, `implementer`, `reviewer`, Goldfish person. Catalog -
`template/contracts/`. The contract makes the group of subagents deterministic and verifiable.

## D-k21. Compiling role context by scope

The context for the role is collected explicitly by the scope of the task (`trivial … complex`):
which documents to load, in what order, what not to load. The agent declares the string `context:
scope=...`. Rules - `template/context/compilation.md`. The goal is not to drag unnecessary things
into context and not to lose normative sources.

## D-k22. SDD metrics and read-only audit

Process metrics have been introduced: trace completeness, orphan count, gate pass rate, spec churn,
rework rate, lead time (`template/metrics/sdd-metrics.md`). The file read-only tool
`template/tools/sdd_audit.py` (`--trace`/`--metrics`/`--json`) and `make audit REPO=...` only
calculate TRACE, orphan requirements/documents, statuses and the number of documentation commits.
Spec churn, gate pass rate, rework rate, lead time require packet/gate history and are compiled
manually or using a project script; orphan implementations require code review. Lead time -
`approved → verified`; the total cycle time `draft → verified` is measured separately. The tool
does not write anything; The correct report is advisory, the input error is code `2`, and not a
successful partial report.

## D-k23. Security/privacy/licensing gate and observation loop

Authority boundaries and tech-enforcement have been expanded:
`template/spec-package/security-checklist.md` - secrets (`BLOCK` when found in diff), PII
(processing declared in spec), licenses/supply chain; write tools and `commit`/`push`/ `merge`/PR -
only with explicit permission. Delivery/observation loop is closed:
`template/spec-package/observation-loop.md` - `delivery → observe → feedback → drift` (spec-drift /
observation-drift / temporal-drift); drift is formalized by a new package, and not by a “silent”
code edit.

## D-k24. Documentation kit layout

Documentation levels are separated so as not to confuse “operational manual” and “full
methodology”:

- **root** - operational documents: `README.md`, `METHODOLOGY.md`, `ONBOARDING.md`, `PROMPT.md`,
  `CHECKLIST.md`, `DECISIONS.md`, `CHANGELOG.md`;
- **`docs/methodology/`** - complete project methodology: `sdd-methodology.md` (SDD theory +
  “concept → artifact kit” map). This is the kit's **own** document, not external help;
- **`docs/reference/`** - reserved for *external* reference materials (third-party
  articles/specifications), if available.

The file was renamed from `docs/reference/Spec-Driven Development  …md` to
`docs/methodology/sdd-methodology.md` (double space and spaces in the name were removed - fragile
for links). README and METHODOLOGY.md contain cross-references to the monograph.

## D-k25. Closing re-audit observations (2026-10-30)

- Managed files, their parents and backup cannot be symlinks; the plan is checked before recording
  and updating the backup. This is an explicit failure, not an implicit change to external files.
- The profile complements the basic rules of the same name, without replacing workflow, evidence,
  specification package and convergence. The Graphify platform is specified by the adapter.
- The installed directory `hosts/` contains a README and a snapshot of `hosts.conf`; adapter
  development is done in the source kit.
- The file auditor has limited raw read-only permission to Markdown selected roots, including
  `.archcore/`; it is not allowing the agent to arbitrarily read/write canonical documents. Any
  entry in `.archcore/` remains via MCP.
- Documentation roots are normalized and verified; Area/ID collisions, read errors, UTF-8 and
  headers - non-zero failure without partial report.
- Toolkit-managed skill `egm-review` and AGENTS block are updated from kit; manual edits within
  managed files are not saved by re-applying.
- CI remains fail-closed until configured; After connecting these checks, step
  `configuration-required` is deleted. Securing a branch requires an actual check `gates` and a
  typed API payload; Remote configuration is performed separately with permission.

## D-k26. Hardlink boundaries, AGENTS markers and complete documentation bypass

- In addition to symlinks, the installer prohibits managed files with `st_nlink > 1`; the common
  inode does not change. The check also works in dry-run, before recording/backup.
- In AGENTS, no markers or exactly one START pair before END are allowed. Damaged/duplicate markers
  fail; the custom suffix is preserved without accumulating newlines when applying again.
- The auditor lists the directories explicitly: traversal error code `2`, not incomplete success.
  Nested symlink directories are not allowed; the real directory inside the repository can be
  selected by a separate root. Symlink aliases of selected roots are still valid.
- With an empty set of roots `documentation_commits=0`, without requesting the entire history.
- Lab 01 indicates a toolkit-managed exception for `egm-review/SKILL.md`.

## D-k27. File types, Markdown fence and bundle integrity

- Existing bootstrap file destinations and auditor Markdown inputs must be regular files.
  FIFO/special types are rejected before opening; the previous restrictions on symlinks/hardlinks
  remain. An internal auditor symlink to a regular file is acceptable, but to a FIFO it is not.
- The parser distinguishes between an opening and a closing fence: the closure does not allow a
  non-whitespace suffix or indentation greater than three spaces. The tutorial text does not create
  `implements`/`verifies` due to a false code block closure. Markdown body line boundaries are
  CR/LF/CRLF only, not VT/FF/NEL/Unicode delimiters.
- `required_groups` in bootstrap specifies the required initial resources of the canonical harness.
  Their absence/unusual file type is a failure before planning and backup. When the required
  content changes, the list is synchronized with the templates.
- Optional profiles and external Graphify integration are not declared mandatory by this list.
  Personas, packages, skills and core tools are not passed silently.

## D-k28. CI Template Boundaries, Tokens, and Line Feeds

- The `template/ci/sdlc-gates.yml.tmpl` template is checked fail-first by `--with-ci`: its absence
  is a pure message, not a traceback. Other optional resources (MCP, profile) are already
  protected; mandatory composition is still in `required_groups`.
- `--project-name` and `--doc-root` values are validated before any entries: any C0 characters
  (including `\r\n\t` and `\x01`/`\x0b`/`\x0c`/`\x1b`), `\x7f`, backtick and wildcard `{{…}}` are
  rejected to avoid injection Markdown/markers and don't break YAML-front-matter generated
  rules/skill.
- Token rendering is a single pass: the substituted value is not re-scanned, so cascading
  substitution (`{{DOC_ROOT}}` inside `REPO_PATH`/`ARCHCORE_BIN`) is not possible.
- Existing user files (`AGENTS.md`, `.gitignore`) are overwritten while preserving their line
  breaks: CRLF remains CRLF, new files remain LF. The content comparison is normalized so
  idempotency is preserved. A file with mixed line feeds is normalized to the dominant one (CRLF if
  there is at least one `\r\n`).

## D-k29. Profile boundaries and `--doc-root`, token contract

- Profile name `--profile NAME` is a single path component: does not contain `/`, does not `.`, or
  `..`. A value of the form `..` gave `PROFILE_DIR=template/`, and the profile rules picked up the
  base `template/rules/*.md`, duplicating the core invariants. Unknown profile and profile
  without `profile.conf` are rejected fail-first before any entries.
- `--doc-root` is baked into the generated rules as "canonical project documentation", so the value
  must be a relative path within the target repository: an absolute path and `..` are rejected,
  otherwise the harness loses portability.
- Tokens `HOST_STATUS`, `RULES_DIR`, `SKILLS_DIR`, `NEUTRAL_ROOT`, `HOST` have been announced in
  the registry. `{{RULES_DIR}}` is used by host-specific templates (`agents-sdlc-block.md`,
  `hosts/opencode/opencode.json.tmpl`); `{{SKILLS_DIR}}` and `{{HOST_STATUS}}` remain a documented
  public extension point (cheat-sheet, module 05, host registry) as long as no template references
  them. `TokenContractTests` ensures that templates only reference declared tokens (no typos).

## D-k30. Clean read of managed files, delayed plan logging and `DOC_ROOT` token

- Reading of any managed file (`AGENTS.md`, `.gitignore`, existing rules, existing MCP config) is
  performed through the checking assistant: non-UTF-8 content and read error - **fail-first** with
  a clean message without traceback and without partial records. This is the same rule as for
  auditor inputs (D-k25), extended to the installer.
- The `created`/`updated` statuses are buffered and printed **after** the plan is actually applied.
  Previously, they were printed in the planning phase, so a failure (for example, a hardlink on one
  of the last files being processed) left dozens of false lines in stdout with a non-zero return
  code.
- The `{{DOC_ROOT}}` token gives a **clean path** without markdown framing. The shell-prose adds a
  border explicitly (`` `{{DOC_ROOT}}` `` in `rules/sdlc-core.md` and `agents-sdlc-block.md`), and
  the YAML-front-matter of the spec template gets `locus: docs/spec` without backticks. Previously,
  the border was included in the token value itself, which is why `locus` contained Markdown
  artifacts that broke the front-matter.

## D-k31. Modern Web Guidance (MWG) integration for web development

Kit provides a web profile as an integration layer for the canonical Chrome recommendations
directory for the browser platform, **without duplicating** the directory itself:

- **web-playbook** `template/playbooks/web.md` — entry point of web tasks: target Baseline,
  guidance channel and call to advisory tool. The build commands remain in the stack playbook
  (`node.md`, etc.) and are not duplicated here.
- **Token `{{BASELINE_TARGET}}`** (`bootstrap.sh --baseline-target BL`, default `Widely available`)
  — target Baseline of the project as a substitution parameter; the value is validated as other
  tokens (D-k28) and bound to `AGENTS.md`/`sdlc-core.md` for the agent context.
- **Advisory-tool** `template/tools/web-legacy-scan.py` - read-only scan of legacy practices using
  a fixed list of signs (modeled on `sdd_audit.py`, D-k22); finds **do not block** the assembly
  (code `0`), an unreadable artifact is marked `inconclusive` and the scan continues, code `2` is
  an argument/environment error only. Included in `required_groups`.

**Boundaries:** kit does not duplicate the MWG catalog - the knowledge remains in the canonical
source (`https://developer.chrome.com/docs/modern-web-guidance`); Each guidance response addresses
exactly one allowed Baseline. Regulatory spec -
`.archcore/web/web-modern-web-guidance-integration.spec.md`. Coverage -
`tests/test_round8_audit.py`.

**Association with spec:** `add_relation` is not added. The edge requires that both endpoints be
documents inside `.archcore/`, and the solutions (D-k22/D-k25/D-k28/D-k30) are consolidated in this
file and are not duplicated in `.archcore/` (D-k24). The relationship is expressed by the reference
`@DECISIONS.md` in the body of the spec; detected via `search_documents(path_ref="DECISIONS.md")`.

## D-k32. External pack `addyosmani/agent-skills` - reference, not dependent

The `agent-skills` pack (MIT; 25 skills + nine slash commands, delivered via `npx skills` or host
plugins) was considered as a candidate for connection to the harness. Solution: **do not embed**.

- Pack - **knowledge content pack**, kit - **installer and governance harness** (template
  rendering, managed block, Archcore canon, gate, evidence, tests). The coincidence of themes is
  almost complete, the mechanics are not.
- About 20 out of 25 skills duplicate already accepted layers (Praxis, `egm-review`/Goldfish,
  skills and environment plugins, templates `spec-package/`/`context/`/`ci/`); Three domain themes
  are unique: UI engineering, API/interface design, code simplification and deprecation.
- Vendoring was rejected: discrepancy in locus specification (PRD/`CONSTRAINTS.md` versus Archcore,
  D-k24), two gate models, a second meta-router next to the triage-skill of the host agent,
  duplication of the host layer (`template/hosts/`), maintenance of other people's content and
  growth in the volume of `template/` (token contract, `required_groups`).

Instead of integration, a reference `docs/reference/agent-skills.md` was created (map “their skill
→ our layer”); If there is a real domain need, individual skills are connected point by point at
the project level (`npx skills add … --skill <name>`) and do not fall into the kit templates.
Precedents of the same class are D-k9 (port of only the unique EGM layer) and D-k14 (Impeccable as
an optional checklist, not a core).

## D-k33. Open Code Review - optional external review engine, not core

Considered `alibaba/open-code-review` (Apache-2.0; CLI `ocr`, Go binary via npm) as a candidate for
enriching the review kit functionality. Solution: **do not build into the core, connection is
optional**, via Gate 5.

- The engine takes the same step as the review-skill of the host agent (review before merge), but
  closes the mechanics, not the procedure: deterministic selection of files and completeness of
  diff coverage, bundling into isolated subagents, review rules with reference to paths,
  positioning and comment reflection modules, machine-readable output (`--format json`), full-file
  scan without diff.
- The process, criteria and format of the verdict (`BLOCK`/`FIX`/`NIT`) remain with the
  review-skill of the host agent; engine findings are included in the evidence bundle as
  `artefact`, uncovered - in `OPEN ITEMS`. This removes the main risk: the project deliberately
  declares a lower Recall, and the “green” run should not look like a passed gate.
- The core remains without external dependencies: the engine is not vendored into the templates,
  the version is assigned to the project side. The preferred mode is delegation (`ocr delegate`):
  the selection of files and rules is provided by the engine, the review is performed by the host
  agent, an LLM key and an external provider are not required. The review and severity criteria are
  not duplicated by the engine rules (double source of truth).
- Precedents of the same class are D-k14 (Impeccable as an optional checklist) and D-k32
  (`agent-skills` as a reference).

Reference - `docs/reference/open-code-review.md`; binding - Gate 5 in `rules/sdlc-gates.md`.

## D-k34. `locus-forge/locus-pi` - different class of system, skills are not integrated

Analysis requested "`locus-forge/locus-skills`". No such repository exists (GitHub API `404`); in
the `locus-forge` organization there is one public repository - `locus-pi`, and it is rated.
Solution: **do not integrate skills**.

- `locus-pi` - executable runtime of workflow orchestration (DSL, child agents, budgets, evidence,
  replay, recovery) plus four skills to it. Their knowledge is how to author and launch the Locus
  Pi work flow, and not how to maintain an SDLC. The transfer would mean dependence of the kit
  core on the Pi and a violation of the host-agnostic invariant (currently only `python3`
  stdlib).
- The intersection with kit is only categorical (the kit has process artifacts, the project has
  runtime), so this is not duplication, but another layer: there is nothing to integrate, nothing
  to replace.
- Valuable techniques are captured as guidelines rather than as embedded code: fresh child agent
  context (already there - Goldfish, D-k9), limited JSON instead of free text (D-k33 course), the
  idea of budgets and run replay. The trust model of the project (workflow JS - trusted code
  without a sandbox, `--approve` for the entire project) is directly opposite to the kit policy and
  is not taken as an example.

Reference - `docs/reference/locus-pi.md`. Class precedents - D-k32, D-k33.

## D-k35. Expansion of the host layer and `merge-toml` (closure of B01–B08 round 2)

The second external audit (2026-11-27, commit `7845d70`) confirmed the host-agnostic nature of the
core, but revealed a critical regression in the new `HOST_MCP_MODE=merge-toml` mode and residual
discrepancies. Solutions:

- **`merge-toml` = full mode of the `codex` adapter.** TOML lines are escaped by a common render
  helper (as in `write-file`), the existing and final TOML are validated via stdlib `tomllib`
  (optionally with degradation if the module is not available on Python < 3.11), managed markers
  are matched only with whole lines, conflicting table `[mcp_servers.archcore]` outside the managed
  block and absorption of top-level keys - **fail-first** before recording. This eliminates the
  regression class `A01` in TOML.
- **Frontmatter of rules is host-specific.** `HOST_RULE_FRONTMATTER=claude` omits empty `paths:`
  (unconditional rule in Claude Code does not have key `paths`); the transformation also applies to
  new profile rules, and not just to the base ones.
- **The host registry is the source of truth for tests.** Regressions iterate over
  `template/hosts/hosts.conf` dynamically, so a new adapter does not fall out of coverage; added
  tests for `claude`/`gemini`/`generic`, `merge-toml`, `HOST_MCP_MODE=none` without `archcore` and
  edits `web-legacy-scan.py` (A12/B05).
- **Reader Boundaries.** `parse_meta` (`sdd_audit.py`) strips entire HTML comments (multiline `<!--
  ... -->` in `# Meta` no longer overwrites `id`/`lifecycle`), raises `ValueError` on broken values
  of known keys, and takes into account `type:` from `# Meta`; `web-legacy-scan.py` checks symlinks
  on each `--path` prefix, scans JS/CSS in `.html` only within `<script>`/`<style>` and commits
  FIFO uniformly.

The results of round 9 (set of hosts `claude`/`gemini`/`generic`, mode `merge-toml`, keys
`HOST_AGENTS_FILE`/`HOST_RULE_FRONTMATTER`/`HOST_DOC_ROOT_CANDIDATES`) are fixed here and reflected
in the edits D-k15/D-k16.

## D-k36. Drift check of managed content (manifest.json + toolkit-drift.py)

The idea was adopted from `locus-skills` (v2): there `md verify`/`md sync --check` track the drift
of managed content, kit did not have such a mechanism. Solution: **add a read-only drift check**
without creating a second source of truth (precedents for ideas from locus - D-k34).

- **Manifest as a comparison base.** `bootstrap.sh` writes `NEUTRAL_ROOT/manifest.json` -
  deterministic (`sort_keys`) registry of managed artifacts with SHA-256 **at the time of
  installation**: `copy` (entire file: rules, playbooks, specification package, contracts, context,
  metrics, hosts, tools, skill) and `managed-block` (segment between markers
  `ai-sdlc-toolkit:start/end` of the root instruction file; the hash is calculated per block, so
  edits outside the block are not considered drift). The manifest is not included in its list and
  is unchanged when run again, so `make verify` remains idempotent.
- **No re-rendering.** Validation compares to *actually installed* content, not re-rendered
  templates - so changing `DOC_ROOT`/environment does not give "false drift" (a pain explicitly
  described in `agents-sdlc-block.md`). Line feed normalization (CRLF → LF) makes the hash platform
  independent.
- **Advisory tool.** `template/tools/toolkit-drift.py` - read-only, stdlib, without network;
  statuses `ok`/`drift`/`missing`/`missing-block`, plus advisory `untracked` (files in managed
  directories outside the manifest). Code `0` always (advisory), `1` - only with `--strict` and
  drift/loss (for gate CI), `2` - argument/environment error. Target `make drift REPO=...` (with
  `--strict`).
- **MCP config is not covered.** Modes `merge-json`/`merge-toml` deliberately merge the MCP
  artifact kit into a user file; hashing the entire file would give false drift from foreign
  servers, so MCP remains outside the manifest.
- **One manifest per repository.** With multiple manifests (several hosts in one repo),
  auto-detection is ambiguous and fails - the required one is specified via `--manifest`.

Coverage - `tests/test_round11_drift.py`.

## D-k37. Structural Debt Ratchet (debt-ratchet.py)

The idea of budgets and run reproducibility was adopted from `locus` (see D-k34): there the tool
had a latch threshold, the kit did not have a mechanism against the gradual increase in structural
debt. Solution: **read-only ratchet with a debt counter** and a stored budget, which by design can
**only decrease**.

- **Single “debt” = sum of aggregates.** Two fixed list rules (`RULES`): `oversized-file` (number
  of sources longer than row threshold, default 400) and `debt-marker` (number of labels
  `TODO`/`FIXME`/`HACK`/`XXX`). Only source files are scanned (`SOURCE_SUFFIXES`);
  documents/configs/data are not included - `TODO` in the README is not a code duty.
- **The budget is a ledger, not a second source of truth.** Stored as
  `NEUTRAL_ROOT/debt-budget.json` (`schema=1`, `metric="ai-sdlc-debt"`, `max_lines`, `budget`,
  `total`); This is a repository state, not a managed kit artifact, so it is outside
  `manifest.json` and outside the drift check (D-k36). Unknown rules are skipped in the budget - a
  “grandfather’s” indulgence when adding new units.
- **Ratchet down only, explicit write.** By default, the tool is read-only. The `--write-budget`
  flag writes the budget atomically (temporary file + `os.replace`) and takes
  `min(stored, current)` for each rule. The budget cannot rise above the accepted level:
  the property is guaranteed by design, not by discipline. The write is refused if the target is a
  symlink/hardlink (the safe write precedent is `validate_output` in `bootstrap.sh`).
- **Advisory tool.** `template/tools/debt-ratchet.py` - stdlib, no network; `--strict` gives code
  `1` for growth over budget (for gate CI), `0` - report (including growth without `--strict` and
  missing budget), `2` - argument/environment error. The threshold `max_lines` is stored in the
  budget; the discrepancy with the current `--max-lines` is marked (`threshold_mismatch`) because
  the comparison at a different threshold is incorrect. Target `make debt REPO=...`.

Coverage - `tests/test_round12_debt.py`.

## D-k38. Lint canonical documentation (docs-lint.py)

The idea of static documentation linting is taken from `locus` (see D-k34): there is a check for
frontmatter, local links and reachability. In kit, the canonical content (`NEUTRAL_ROOT`) is set by
the `{{…}}` token renderer (see the `TOKENS` contract in `bootstrap.sh`), and both classes of
defects - broken local links and unrendered/unknown tokens - have not been checked before.
Solution: **read-only Markdown** managed content linter.

- **Four Fixed List Rules** (`RULES`): `broken-link` (local link not resolving to existing
  repository file), `unrendered-token` (name from contract `TOKENS` left unrendered),
  `unknown-token` (name outside contract) and `malformed-token` (single `{{` without closure).
  External URLs, `mailto:`/`tel:`/`data:` and pure anchors `#…` are skipped - these are not local
  targets.
- **Links resolve relative to the file's directory.** The linter parses inline links
  `[…](target)`, including space-containing targets enclosed in `<…>`, and reference-style
  definitions `[label]: target`. It normalizes relative targets with `urllib.parse.unquote`,
  strips fragments and query strings, and reports targets that are missing or outside the
  repository. Both checks skip text in single-backtick inline code spans: `[…](target)` and
  `{{NAME}}` illustrate the syntax there. The linter skips link checks inside fenced code
  blocks so examples do not fail the gate, but it still scans those blocks for tokens.
  A closing fence must use the same character as the opening fence and be at least as long,
  so nested examples cannot close a longer fence.
- **Advisory tool.** `template/tools/docs-lint.py` - stdlib, no network; `--strict` gives code `1`
  for finds (for gate CI), `0` - report (including finds without `--strict` and no rules), `2` -
  argument/environment error. Auto-bypass - neutral host root (`.trae/ai-sdlc` | `.ai-sdlc`);
  explicit `--path` (more than one is possible) override the roots. Traversal without following
  symlinks, `SKIP_DIRS` and dot directories are skipped, unreadable files are marked `inconclusive`
  without stopping. Target `make docs-lint REPO=...`.

Coverage - `tests/test_round13_docs_lint.py`.

## D-k39. Risk classification of the review route (review-risk.py)

The risk taxonomy is adopted from `locus` (see D-k34): there, before planning, the change is
assessed along the axes “consequences · coverage · recovery · uncertainty · powers” and the level
`low`/`medium`/`high`/`critical`. The kit had a **review gate** (see `rules/sdlc-gates.md`, point 5
- post-code review before merge), but there was no way to **select a review route** based on the
composition of the changes. Solution: **read-only risk classifier** changeset.

- **File level - maximum for signals.** Signals - fixed lists in the tool itself: `PATH_RULES` (12
  rules along the path - migrations/DDL, secrets materials, authentication/rights, public API,
  infrastructure/CI, governance-harness kit, dependencies, configs, competition, tests,
  documentation, assets) and `CONTENT_RULES` (3 rules along **added lines** diff - hardwired
  secret, destroying SQL, suppressing verification). The file level is the maximum for matched
  signals, the change level is the maximum for files.
- **The risk does not determine the size of the diff.** Extensive documentation editing remains
  `low`: the level depends on the nature of the change, and not on the number of lines (directly
  adopted from `locus`).
- **Unknown is conservative.** A file without signals is classified by `FALLBACK`: recognized
  source (`SOURCE_SUFFIXES`) - `medium`, other - also `medium`. No signal does not** mean `low` and
  does not mean `critical`.
- **Source - git or explicit paths.** By default `git diff --name-status -M <BASE>` (`BASE` =
  `HEAD` - uncommitted and already committed edits over BASE); when renaming/copying, the **new**
  path is taken, the content rules are not applicable for the remote file (there is no content).
  Alternatively, `--path` (more than one is possible) reads the entire file and overrides git.
  Lines that do not have added lines in the `-U0` diff are marked `inconclusive` (for example,
  binary or pure-delete edits) without stopping.
- **Advisory tool.** `template/tools/review-risk.py` - stdlib, no network; code `0` — report
  (including for risks without `--strict`); `1` - only when `--strict` and the threshold
  `--fail-on` is reached (default `high`); `2` - arguments/environment error (no git, unknown ref,
  path outside the repository/missing). Errors are printed to stderr as `Ошибка: …` without
  traceback; stdout is empty. Target `make risk REPO=...`.

Coverage - `tests/test_round14_risk.py`.

## D-k40. Golden/differential host portability fixtures

The idea of golden/differential fixtures was adopted from `locus` (see D-k34): there behavior is
fixed by standard (“golden”) artifacts and an equivalence matrix, and the deviation of the observed
from the standard is regression. In kit, the layout depends on the host adapter
(`template/hosts/<NAME>/host.conf`), and the error in the adapter (rules directory, agent file, MCP
mode) was previously detected only indirectly.

- **The layout reference** (`tests/fixtures/host-layout.json`, schema `ai-sdlc.host-layout.v1`)
  stores for each registry host the adapter facts (neutral root, rules and skill directories, agent
  file, MCP mode and path) and a **normalized** list of installed files (POSIX paths, sorting;
  machine-dependent `.git`/`.sdlc-backup-A` excluded).
- **Equivalence matrix** (`tests/fixtures/host-equivalence.json`, scheme
  `ai-sdlc.host-equivalence.v1`) fixes differential invariants: canonical set
  (`playbooks`/`agents`/`spec-package`/`contracts`/`context`/`metrics`/`hosts`/`tools`/
  `manifest.json`) **is the same in composition for all hosts**, and the government subdirectory
  `rules/` lies in the neutral root **if and only if** when `HOST_RULES_DIR` is a subdirectory of
  `HOST_NEUTRAL_ROOT`.
- **Fixtures are a test artifact**, they are not installed in the target repository and are not
  included in `required_groups`. Regression - `tests/test_round15_hosts_golden.py`; the test
  applies `bootstrap.sh` in a temporary repository for each host and compares what is observed with
  the standard. An intentional change in the layout requires a conscious update of the standards
  (`AI_SDLC_UPDATE_FIXTURES=1 python3 -m unittest discover -s tests -p 'test_round15_*.py'`).

Coverage - `tests/test_round15_hosts_golden.py`.

## D-k41. Skill index and recommendations (skill-index.py)

The skill inventory with recommendations was adopted from `locus` (`locus.skill-inventory.v1`, see
D-k34): there the skill catalog is accompanied by annotations `KEEP`/`REVIEW`/`MERGE_CANDIDATE`/
`REMOVE_CANDIDATE` and provenance fields. kit does not have a skill registry, so the index is
**derived from the file system**: skill - directory with the file `SKILL.md`.

- **Facts and recommendations.** For each skill, facts are collected (name/description from
  frontmatter, version, license, sign of external provenance for the keys `source`/`origin`/
  `upstream`, size, number of files, hash `SKILL.md`) and the rules of the fixed list `RULES` are
  triggered: `missing-frontmatter`/`missing-description`/`oversized`/`unlicensed-external` -
  `REVIEW`; `duplicate-name`/`duplicate-content` - `MERGE_CANDIDATE`; `stub` - `REMOVE_CANDIDATE`.
- **Skill level - maximum according to the rules**, repository level candidates (duplicates) mark
  all participants. A recommendation is a **suggestion**, not an action: the tool does not rename
  or delete anything.
- **Advisory tool.** `template/tools/skill-index.py` - stdlib, no network; bypass without following
  symlinks (symlink-`SKILL.md` and symlink-directory → `inconclusive`), service/assembly
  directories (`.git`, `.sdlc-backup-A`, `SKIP_DIRS`) are skipped; **auto-root - entire
  repository** (`--path` is not specified), explicit `--path` (several are possible, only existing
  directories within the repository) override roots. Code `0` - report (including for
  recommendations without `--strict` and when there are no skills), `1` - only for `--strict` and
  the presence of at least one non-`KEEP` recommendation, `2` - argument/environment error. Target
  `make skills REPO=...`.

Coverage - `tests/test_round16_skills.py`.

## D-k42. Single-call context assembly (context-pack.py)

The “one call per assembly” contract is adopted from `locus` (ADR-012 “One context call per skill
run”, see D-k34): the context is assembled with one deterministic call from categories in an
unchanging order, the size limit cannot be exceeded (`CONTEXT_TOO_LARGE`), and an incomplete or
unreadable input is **rejected entirely** - “a partially loaded context silently loses the source.”
kit has a manual `context/compilation.md`, but there was no tool to materialize her contract.

- **Planes in a fixed order.** Assembly proceeds along the planes `knowledge` → `execution` →
  `verification` (table columns `compilation.md`), inside the plane along the path. Sources are
  specified explicitly (`--knowledge`/`--execution`/`--verification`, several are possible): kit
  host is agnostic and does not know the structure of a specific project.
- **Scope specifies allowed and required planes** (`trivial`/`small`/`standard`/
  `complex`/`debug`/`vague`/`onboard`). A plane outside the scope is rejected
  (`PLANE_NOT_IN_SCOPE`) - “extra context blurs the requirements” - direct antipattern
  `compilation.md`; absence of a mandatory plane - `CONTEXT_INCOMPLETE`.
- **Markers and fixation line.** A single block is framed by `<!-- ai-sdlc-context:begin/end -->`,
  each source is framed by markers `source`/`source-end`; at the end the canonical string `context:
  scope=…, sources=[…], graph=on|off` is printed.
- **Size limit (262,144 bytes by default).** Exceeded - failure `CONTEXT_TOO_LARGE`; text is
  **never** truncated. The tool does not write anything; stdout is a single block.
- **Return codes (modeled on ADR-012, unlike other kit tools).** `0` - assembled; `1` -
  `INTERNAL_ERROR`; `2` - argument/environment failure (`INVALID_ARGUMENT`, `UNKNOWN_SCOPE`,
  `PLANE_NOT_IN_SCOPE`, `DUPLICATE_SOURCE`, `PATH_ESCAPE`, `CONTEXT_TOO_LARGE`, `ROOT_NOT_FOUND`);
  `3` - source/path not allowed (`SOURCE_NOT_RESOLVED`, `SOURCE_UNREADABLE`); `4` - invalid scope
  state (`CONTEXT_INCOMPLETE`). On any non-zero code, stdout is empty. Target `make context
  REPO=... SCOPE=... ARGS="…"`.

Coverage - `tests/test_round17_context.py`.

## D-k43. Closing observations of the fifth external audit (2026-11-30)

Fifth external audit (object `58f9a84`, 0 BLOCK / 13 FIX / 8 NIT, findings A01–A21) - the first
round with **live** verification of non-TRAE hosts (opencode and Claude Code). It confirmed the
agent-agnostic adapter layer; Residual problems lay in "process anchor points" and consistency of
documentation with code. Essential:

- **File audit follows autoroot** (A01). The rules render `sdd_audit.py --docs-root` and the
  documentation root is derived from `manifest.json` (`manifest_doc_root`); non-standard `DOC_ROOT`
  (`--host trae` with `.trae/specs`) no longer gives a false “no requirements” - the engine and the
  installed harness converge.
- **`review-risk.py` sees untracked files** (A02/A03/A20). The most dangerous classes (secrets,
  migrations) are most often new files, so the set is taken through `git diff --name-status -z`
  **plus** `git ls-files --others`; in the absence of HEAD, the base is an empty tree (`4b825dc…`).
  Paths are read without C-escaping (`core.quotePath=false`), so Cyrillic/spaces/tabs are
  classified equally with Latin. `destructive-migration` is left only for migration directories
  (SQL outside them is `medium`, criticality is in the content rule).
- **`debt-ratchet.py`: budget threshold and fair read-only** (A04/A05). `--max-lines` is taken from
  `budget.max_lines` by default; `--write-budget` with a divergent threshold is rejected, and a
  divergence under `--strict` gives a non-zero code. Budget record - atomic (`mkstemp` +
  `os.replace`, rights `0644`); the read-only invariant is narrowed **by explicit exception** in
  `AUDIT-PROMPT.md`, `README.md` and `template/tools/README.md`.
- **Schema 2 manifest and host merge** (A06/A21). Artifacts in `manifest.json` are merged using the
  `host` key, so installing a second host with a common neutral root does not overwrite the records
  of the first; added `kit_version` (from `VERSION`) and `kit_commit`. The targets `make drift` and
  `make debt` forward `ARGS` - otherwise, with different neutral roots, there is nothing to
  transmit `--manifest`/`--budget`.
- **New tools are process bound** (A07). `context-pack.py` - step “Collect context” (workflow p.
  4), `review-risk.py` - Gate 5, `toolkit-drift`/`docs-lint`/`debt-ratchet` - Gate 8 and commented
  steps of the CI template; lists are synchronized in `ONBOARDING`, `CHECKLIST`, `cheat-sheet` and
  reading list `AUDIT-PROMPT.md`.
- **`context-pack.py`: secrets, markers, `vague`, symlinks** (A08/A09). A source that matches the
  secrets pattern is rejected (`SECRET_SOURCE`); sources are surrounded by a fence, and kit's own
  markers in the content lead to `SOURCE_HAS_MARKERS`; scope `vague` added to `SCOPE_PLANES` and
  table `compilation.md`; symlink policy is the same as `web-legacy-scan.py`/`sdd_audit.py`.
- **Profile and host compatible** (A10). An empty `HOST_GRAPHIFY_PLATFORM` gives a warning and
  skips the graphify step (as if there were no binary), so `--host generic --profile algoinsight`
  is no longer fatal.
- **Adapter process points declared** (A11). `HOST_TRIAGE_SKILL`/`HOST_REVIEW_SKILL` (with the
  value `none` = built-in procedure) and tokens of the same name close the dangling link to the
  “triage-skill of the host agent”.
- **spec kit is traced by its own detector** (A12). MWG-spec clauses received IDs (`## R-001`...`##
  R-010`, `- Q-001`...`- Q-004`), connections lead to artifacts and tests; the hanging node
  `ADR-D-k31` is removed, solutions are addressed as text `@DECISIONS.md`. Result: 14 requirements,
  `trace completeness: 1.0`, 0 orphan.
- **Documentation is provided for the code** (A13/A14). `D-k39` - 12 rules (not 13), `D-k41` -
  auto-root "entire repository", `--graph` = code map (Graphify); `docs-lint.py` parses `<…>`
  targets with spaces and reference-style definitions, the fence is closed only with the same
  character with a length no less than the opening one.
- **Runbook boundaries** (A15–A20). The step for regenerating golden fixtures is in the
  instructions for adding a host; host-specific MCP activation - in `ONBOARDING`/`CHECKLIST`
  (approval of project-scope `archcore` in Claude Code, `opencode service stop`, gemini/codex
  session restart); empty `DOC_ROOT` is rendered as `<не задан>`; TOML validation in Python < 3.11
  produces a warning.

Coverage - `tests/test_round18_audit.py` (new set), as well as updated rounds 6-17.

## D-k44. External memory layers outside the core (Hindsight)

We considered the integration of **Hindsight** (`hindsight.ai/oss`) - the agent’s long-term memory
(`retain`/`recall`/`reflect`) on top of Postgres+pgvector, which feeds the agent project-specific
solutions from git history and dialogues and writes “pages” (architecture, conventions). The niche
overlaps with an existing layer: canonical source of truth (`<NEUTRAL_ROOT>`), decision log
`DECISIONS.md`, and spec `.archcore` (MCP `archcore`).

**Solution: do not integrate into the core.** Hindsight contradicts four invariants - it requires
a server/network and npm runtime (zero-dependency), constantly writes memory (read-only), edits
**user** configs in `~/` (host-agnostic: kit writes only in `<NEUTRAL_ROOT>`) and has its own
`autoUpdate` (idempotency). Installation - your own command `npx
@vectorize-io/hindsight-coding-agents install <harness>`, adding hooks + MCP server `hindsight` +
companion-skill.

Like **Graphify**, Hindsight is an external **optional** layer: kit only documents the boundary
(`template/hosts/README.md`, `ONBOARDING.md`) and does not embed it in `bootstrap.sh`. If the user
is already using Hindsight, it is treated as an index on top of git history, but **not** as a
harness source of truth.

Coverage -
`tests/test_repeat_audit.py::DocumentationAuditTests.test_external_memory_layer_is_documented_as_out_of_scope`.

## D-k45. External design skills outside the core (UI UX Pro Max)

We considered the integration of **UI UX Pro Max** (`uupm.cc`, MIT) - an AI skill “design
intelligence” (80 UI styles, 194 palettes, 74 font pairs, 141 UX rules, design system generator; 22
stacks). The domain is **orthogonal** SDD-harness: kit controls specifications, routing and gate,
not visual design.

**Solution: do not integrate into the core.** The skill is installed with its own CLI (`npm i -g
ui-ux-pro-max-cli` → `uipro init --ai <agent>`), which introduces an npm dependency (violation of
zero-dependency), lays out a large payload of data and `--global` writes to `~/` (entry outside
`<NEUTRAL_ROOT>`). The search part of the skill is python stdlib without a network, and this is the
only thing that matches the invariants.

Kit only documents the boundary (`template/hosts/README.md`, `ONBOARDING.md`) and **doesn't** build
the skill into `bootstrap.sh`. The role is an external companion to the web playbook: visual
system, while `template/playbooks/web.md` is responsible for web standards. There is no
interference with the kit tools: `toolkit-drift` considers `untracked` only direct `.md/.py/.conf`
files in artifact directories (foreign skill subdirectory is ignored), `debt-ratchet` skips dot
directories and non-source files, `docs-lint` scans only `<NEUTRAL_ROOT>`.

Coverage -
`tests/test_repeat_audit.py::DocumentationAuditTests.test_external_design_skill_is_documented_as_out_of_scope`.

## D-k46. Open development model and license

The project is transferred to open-source mode: external contributors come through issue and pull
requests, core changes - only through PR with green CI.

**License - MIT.** Selected as the least restrictive and most common for tools/kits, does not
prevent adoption in companies. The Apache-2.0 alternative (explicit patent grant) is rejected for
the sake of simplicity. Third-party layers retain their licenses (Apache-2.0 for Impeccable, MIT
for UI UX Pro Max) and **are not relicensed**.

**Community Artifacts:** `LICENSE`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md` (Contributor Covenant
2.1), `SECURITY.md`; templates `.github/ISSUE_TEMPLATE/` and `.github/PULL_REQUEST_TEMPLATE.md`.
Documents are maintained bilingually: English by default with a Russian twin (D-k49).

**Automation.** CI `.github/workflows/ci.yml` (job `gates` = `make test` + `make lint`) - mandatory
check of the `main` branch; release-harness on tag `vX.Y.Z` checks the tag against `VERSION` and
publishes notes from `CHANGELOG.md`. The `main` branch is protected: PR before merge, mandatory
check `gates`, linear history, force-push prohibited; bypass by the administrator is allowed
(`enforce_admins=false`) so that the maintainer does not lose access to his own branch.

Coverage of change invariants - Section "Core Change Rules" in `CONTRIBUTING.md`.

## D-k47. `lite` mode instead of a separate project

A full harness is overkill for a small one-owner project. The shortened process was added as an
installer mode for `--mode lite`, and not as a separate kit: D-k10 has already rejected the
maintenance of two kits, and profiles (D-k11) only complement the rules and cannot shorten them.

- `full` remains the default mode, its files are not changed; `mode` has been added to the
  manifest.
- After acceptance, the plan is deleted in `lite` and stored in `full`: the result is saved by the
  specification.
- Praxis is optional: the debugging and checking procedure is described in the rule itself.
- The mode changes in both directions. Only unmodified files from the manifest inside the kit
  directories are removed; the manifest is written last, so the interrupted transition can be
  repeated.
- Project features are stored in the root instruction file outside the managed block.
- One per repository mode: the root instruction file is shared between hosts.
- The status is “experimental” - up to a pilot on a project for which the rule was not written.

Specification: `.archcore/lite/lite-mode.spec.md`. Test coverage: `tests/test_round19_lite.py`.

## D-k48. External generative-UI runtime outside the core (Open Intelligent UI)

We considered the integration of **Open Intelligent UI** (`wzc520pyfm/open-intelligent-ui`, MIT) —
a generative-UI runtime: the IUI markup language, a parser and expression interpreter, five
renderers (`@open-intelligent-ui/{react,vue,svelte,solid,web}`), the DESIGN.md token pipeline, a
system-prompt builder with a checker and repair loop, and three agent skills (`integrate`,
`intelligent-ui`, `motion`). The domain is **orthogonal** to the SDD harness (D-k45): kit controls
specifications, traceability and gates, not interfaces. By class this is a **product runtime**, not
a harness layer (D-k34).

**Solution: do not integrate into the core.** Embedding breaks the invariants: an npm/pnpm runtime
and a scaffold (`npm create open-intelligent-ui`) instead of zero-dependency (`python3` stdlib), and
a new application tree outside `<NEUTRAL_ROOT>`. Vendoring the skills was rejected on the D-k32
grounds — the core would depend on a foreign markup language and package set. There is also a **name
collision**: here `DESIGN.md` is a design-token file read by the renderer and the model, while in
the specification package `DESIGN.md` is an ADR (D-k14 forbids a competing `DESIGN.md`); merging them
would break document classification in `.archcore/`. There is no duplication, so there is nothing to
replace.

Instead of integration, a reference `docs/reference/open-intelligent-ui.md` was created (map “their
capability → our layer”). If a project really needs a generative interface, it is wired in pointwise
at the project level (`npm create open-intelligent-ui@latest <dir>`, template `workbench` for
read/write host tools; skills copied into the project skill directory; version pinned project-side),
and the runtime's `DESIGN.md` is kept apart from the specification package's `DESIGN.md`.
Techniques worth taking (not skills): skills generated from one canonical guide
(`pnpm generate:skills`), a checker that reads a reply the way the renderer would, and
frame-by-frame preview before motion counts as done.

Reference — `docs/reference/open-intelligent-ui.md`. Class precedents — D-k32, D-k33, D-k34, D-k44,
D-k45.

## D-k49. Bilingual documentation: English default with Russian twins

The project targets an international audience, so English is the default language of the
documentation while the Russian original is preserved. There is **no i18n engine**: a page and its
translation are two adjacent Markdown files — `NAME.md` (English) and `NAME.ru.md` (Russian) — and a
one-line switcher at the top of each page links to the counterpart
(`**English** | [Русский](NAME.ru.md)` and `[English](NAME.md) | **Русский**`).

Public documentation (root files and `docs/`) was converted first. The installed content follows
the same rule, with one constraint: `bootstrap.sh` copies `template/` either by a non-recursive
glob (`*.md` at the top level of a directory) or by explicit name. Therefore:

- in glob-copied directories the Russian twin is installed next to the English page, so the English
  page carries the switcher and its link resolves in the target repository (21 installed twins);
- in explicitly copied files (rules, `SKILL.md`, `agents-*-block.md`) the twin is not installed, so
  no switcher is added — the Russian source still travels with the kit as `NAME.ru.md` (7 files);
- two Russian twins must never be installed (`spec-package/SPEC.tmpl.md` and
  `profiles/algoinsight/rules/sdlc-core.md`); they live under a `_ru/` subdirectory, which the
  non-recursive glob skips.

The installer output stays in Russian — this change concerns documentation files only. Commands,
flags, template tokens (`{{…}}`), and requirement IDs (`R-001`, `AC-001`) are never translated.

Coverage — `tests/test_repeat_audit.py::DocumentationAuditTests.test_documentation_language_switchers_are_reciprocal`;
the installed twins are part of the golden layouts `tests/fixtures/host-layout.json` and
`tests/fixtures/host-equivalence.json`.

## Core invariant

**Idempotency:** Running `bootstrap.sh` again without changing the source does not change the
target repository tree. Both branches of working with the MCP config (create and merge) bring JSON
to a single format (`json.loads` → `json.dumps(indent=2)`), otherwise the first and second runs
would give a different type of file. For `merge-json`, if there is no target file, the entire
template is taken (saves `$schema` and other host keys).
