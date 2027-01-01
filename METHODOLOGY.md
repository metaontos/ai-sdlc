**English** | [Русский](METHODOLOGY.ru.md)

# AI-SDLC Methodology (portable)

Agent-assisted development process: **host agent rules + Archcore MCP + SDD
process**, optionally Graphify (code map) and Archify (visualization). This document is not tied
to a specific project, language, or stack — it is the core of the `ai-sdlc` kit.

This is the **concise operational** methodology. The full methodology (SDD theory, rationales,
the "concept → kit artifact" map) is in
[docs/methodology/sdd-methodology.md](docs/methodology/sdd-methodology.md).

Terms: *harness* — a set of rules and configs applied to a repository; *kit* — this
repository (`ai-sdlc`) with templates and `bootstrap.sh`.

## 1. Process layers

| Layer | What it is | Where it lives |
|---|---|---|
| **Host agent** (adapter) | harness layout for a specific agent | `template/hosts/<NAME>/` → `--host` |
| Host agent rules | always-on and conditional agent behavior rules | `<repo>/<HOST_RULES_DIR>/` |
| MCP | `archcore` server for working with canonical documents | `<repo>/<HOST_MCP_PATH>` |
| Archcore | specs / ADR / rules / plans as structure | `<repo>/.archcore/` |
| Host workflow | cycle `triage → design → plan → tdd/debug → review → ship` | host agent facilities |
| CI / gates | checks on PR and branch protection | `<repo>/.github/` |
| Graphify / Archify | structural code map and visualization (Phase 2) | `graphify-out/` |

Key idea: **changes are planned as documents** (Archcore), not "in words",
and obey a single SDD cycle with explicit gate points.

The process core is **agent-agnostic** (§13): what is described in §2–§10 and §14–§18 does not depend
on the host. The host is an adapter that defines *where* rules/skills are placed and *how*
MCP is declared. The reference is TRAE; `codex`/`opencode`/`pi`/`claude`/`gemini`/`generic` have status `verify`.

## 2. Hierarchy of sources of truth

1. `.archcore/` — canonical specifications, ADRs, rules, and plans for **new** changes.
   Reading and writing — only via Archcore MCP tools.
   Limited raw read-only exceptions: the given Goldfish persona spec and
   the file-based `sdd_audit.py` in selected roots. Writing outside MCP is not allowed.
2. Project canonical documentation (`DOC_ROOT`; auto-detect candidates are set by the host
   adapter, e.g. `docs/spec`, `docs`) — existing documentation. Edit as is;
   **do not duplicate** requirements from `.archcore/`.
3. `<AGENTS_FILE>` (root and local, e.g. `AGENTS.md`) — repository engineering rules.
4. `README.md` — run and check commands.
5. Existing tests and public contracts.
6. `graphify-out/graph.json` — structural code map (if built).

If documents contradict the code — the contradiction is **not silently resolved**: describe it
and request the user's decision.

## 3. Mandatory workflow

Before a task that changes code, the agent loads the host agent triage skill (the name is set by the
host adapter) and declares a line:

```text
triage: scope=<trivial|small|standard|complex|debug|vague|onboard>, loading=<skills>
```

(add `topology=multi-module` if the change affects several modules/repositories).

Classification (triage):

| scope | Signal | What is plugged in |
|---|---|---|
| `vague` | the task space is undefined | `design` |
| `trivial` | typo, rename, docs only, ≤1 line, pure question | — |
| `small` | one function, one file, ≤50 LOC, or tests only | `tdd` |
| `standard` | a feature or a change to source code | `design`, `plan`, `tdd`, `review` |
| `complex` | new system, ≥5 tasks, parallel edits | `design`, `plan`, `worktree`, `subagents`, `review`, `ship` |
| `debug` | broken, regression, failing test | `debug` |
| `onboard` | existing project without a tech spec | `onboard` |

If several fit — choose the smaller. `feature change` = a change to the public
contract; `source code` = code/schema/config that change behavior; docs, tests, examples,
CI, and tooling do not count.

Then:

- `standard`/`complex`: design → **Goldfish spec review** → **spec approval** →
  plan → **plan approval** → tdd/debug → **convergence** → review → ship.
  Code does not change until the plan is approved.
- Goldfish review — a mandatory design gate (skill `egm-review`): a swarm of read-only
  zero-context subagent personas gives findings `BLOCK`/`FIX`/`NIT`; `BLOCK`s
  are closed before spec approval. A port of the unique layer of the Elephant-Goldfish Model (see §10).
- `trivial`/`small`: straight to tdd.

## 4. Approval gates

The process has nine gate points at which the agent **must** stop (full scenarios are
in `template/rules/sdlc-gates.md`):

| # | Gate | When | Pass condition |
|---|---|---|---|
| 1 | design gate | before spec approval (`standard`/`complex`) | Goldfish review conducted, report in `.archcore/`, `BLOCK`s closed |
| 2 | spec approval gate | spec approval | package status `review → approved` |
| 3 | plan gate | after the plan is built | plan approved by the user |
| 4 | convergence gate | before review | code and spec reconciled (§15); discrepancies closed |
| 5 | review gate | after implementation | review passed, findings closed |
| 6 | security/privacy/licensing gate | before merge | secrets/PII/licenses checked (§17) |
| 7 | approval gate | before any `commit`/`push`/`merge`/PR/deploy | explicit user permission |
| 8 | CI gate | on PR | mandatory checks green |
| 9 | observation gate | after rollout | spec signals checked, drift filed (§18) |

Review report format: `BLOCK` (must not merge) / `FIX` (fix before merge) / `NIT` (minor).
At design/implement/review/security/release an **evidence bundle** is mandatory (§14).

## 5. Document routing

- `design`/`plan` create the specification and plan via **Archcore MCP** (`create_document`)
  in `.archcore/`. Direct file-write to `.archcore/*.md` is forbidden.
- `archive`/`ship` **do not delete** `.archcore/` documents; they bring them up to date via
  `update_document` (status `accepted` — after user confirmation).
- A new entry is created as `draft`; `accepted` — only after confirmation.

## 6. Permissions and secrets

- Never perform `commit`, `push`, `merge`, PR, or deploy without explicit permission.
- Changes to `.archcore/` — only via MCP.
- Write tools (production, DB, deploy) — only with explicit permission.
- Never read `.env` and files with secrets; do not pass secrets into prompts.
- MCP configuration and code contain no secrets — only environment variables.

## 7. Adoption phases

- **Phase 0 — kit.** Preparing the portable core (this repository).
- **Phase 1 — rules + MCP + Archcore.** `bootstrap.sh` applies the harness to a repository
  (opt. `--profile NAME`, see §11), then `archcore init` creates `.archcore/`.
  Verification — per `CHECKLIST.md`.
- **Phase 2 — code map and visualization.** Graphify and Archify, CI and branch protection.
- **Phase 3 — automation.** host hooks (`HOST_HOOKS`), multi-module topology, semantic pass.

## 8. Optional: Graphify and Archify (Phase 2)

- **Graphify** — structural code map. Installation: `graphify install --platform <PLATFORM> --project`,
  where `<PLATFORM>` is `HOST_GRAPHIFY_PLATFORM` of the selected adapter (`trae` for TRAE);
  queries: `graphify query`, `graphify path`, `graphify explain`; artifact `graphify-out/graph.json`.
- **Archify** — architecture visualization (Node.js CLI: `finalize`, `compare`).
- Both are **not mandatory** for Phase 1. If the binary is not installed, the harness works without them;
  references to the map in the rules are marked as "if built".

## 9. What to do when the process changes

1. Edit templates in `template/`.
2. Run `bootstrap.sh` across target repositories (idempotent).
3. Update `DECISIONS.md` if a core decision changed.

## 10. Goldfish review (design gate)

A port of the unique layer of the Elephant-Goldfish Model (Google): a **pre-code** design review
of the specification by a swarm of isolated read-only subagent personas.

- Skill: `<SKILLS_DIR>/egm-review/SKILL.md`.
- Personas: `{{NEUTRAL_ROOT}}/agents/egm-{zoom-out,comprehension,critic,readiness}.md`
  (for TRAE — `.trae/skills/` and `.trae/ai-sdlc/agents/`).
- Each subagent receives **only** the path to the spec file and its own persona — no dialog
  history, no code, no other personas (zero context).
- Subagents read only the given raw spec file `.archcore/**` **read-only**;
  the report in `.archcore/` is **written only** by the Elephant agent via MCP. The second limited
  exception is the file auditor (§19); it does not extend the Goldfish persona context.
- Result: findings `BLOCK` / `FIX` / `NIT`. `BLOCK`s are closed before the plan gate.
- Distinction: `egm-review` — pre-code (spec); the host agent review skill — post-code (before merge).

The full EGM is not ported: `brainstorm`/`draft` overlap with the `design`/`plan` phases
and Graphify, and `plugin install` does not support TRAE.

## 11. Profiles (`--profile`)

The base core is project-agnostic; the specifics of a project family are expressed by a **profile** —
the `bootstrap.sh --profile NAME` flag. The profile is overlaid on top of the base rules:

- `template/profiles/<NAME>/rules/*.md` — additional context: files with matching
  names are appended to the end of the base rule without replacing the common invariants;
- `template/profiles/<NAME>/profile.conf` — defaults for `DOC_ROOT_DEFAULT`,
  `RUN_GRAPHIFY_INSTALL`.

An unknown profile is **fail-first**, before any write to the target repository. Example:
`algoinsight` (bricks/prediction/engine family) — locus `docs/spec/<slug>/README.md`,
`topology=multi-module`, auto `graphify install`.
When `RUN_GRAPHIFY_INSTALL=1`, the adapter must set `HOST_GRAPHIFY_PLATFORM`.

### `lite` mode

`--mode lite` — a reduced composition of the same harness, not a separate methodology. It retains the
specification in `.archcore/`, owner approval before code, tests, and the ban on publishing without
permission. There is no Goldfish review, evidence bundle, convergence, or profiles. Task size —
`small`, `debug`, or `standard`. The remaining sections of this document describe `full`.

## 12. Optional: Impeccable (UI review before merge)

An additional, **optional** review layer for user-facing UI surfaces (iOS/Android)
before merge: a checklist `audit → harden → adapt → clarify`. Not a core of the process and not a replacement
for the main process/Archcore — the source of truth for requirements remains with Archcore.

- Scope — UI only (not backend, BLE, calculations, managers).
- Value condition — a real visual/runtime gate (screenshots, VoiceOver, Dynamic Type);
  without UI evidence the value is close to zero.
- Does not introduce competing `PRODUCT.md`/`DESIGN.md`, hooks, or a global installation.

Pilot outcome: a useful addition; an advantage over the main process/Archcore was not confirmed;
rollout — by a separate decision per project. Details — D-k14.

## 13. Agent-agnostic layer (hosts)

The methodology describes *what* is required of the environment; a specific agent implements it by its own
means. So that changing the agent does not rewrite the process, the host contract is factored out into an explicit
layer — `template/hosts/`.

**Host contract** — six capabilities (degree of obligation in parentheses):

1. persistent instructions (mandatory);
2. reusable procedures (mandatory);
3. tools/MCP (mandatory);
4. isolated subagents (needed for the design gate);
5. hooks/automation (optional);
6. external CI/CD (mandatory).

**Adapter** — a `template/hosts/<NAME>/` directory with `host.conf` (`KEY=VALUE`): name, status
(`reference`/`verify`), neutral root, rules and skill directories, MCP path and mode
(`merge-json`/`merge-toml`/`write-file`/`none`), subagent/hook support.
`bootstrap.sh --host NAME` selects the adapter (`trae` by default); an unknown host is
**fail-first**, before any write to the target repository.

Rules are factored out into a common source and do not depend on the host: the adapter sets only the *directory*.
Canonical content (`playbooks/`, `spec-package/`, `contracts/`, `context/`,
`metrics/`, `tools/`, `agents/`, `hosts/`) is placed in the host neutral root.
The registry is `template/hosts/hosts.conf`; the correspondence table for `trae`/`codex`/`opencode`/`pi`/
`claude`/`gemini`/`generic` and the procedure for adding a new host — in `template/hosts/README.md`.

## 14. Canonical specification package

A specification is not a single file but a **versioned package of interrelated normative
artifacts** with a single owner, lifecycle, and a set of evidence per gate.
Composition: `SPEC.md`, `PLAN.md`, `DESIGN.md`/ADR, `RESEARCH.md`, `EVIDENCE.md`, `TRACE`
(see `template/spec-package/`).

**Status scale** (lifecycle of the package and each document):

```text
draft → review → approved → implemented → verified → superseded
                     │            │            │
                     └────────────┴────────────┴──► rejected
```

Transition rules and mandatory evidence — in `spec-package/README.md`. The Archcore
tool operates with a coarse scale (`draft`/`accepted`/`rejected`); the exact step (`review`/`implemented`/
`verified`/`superseded`) is recorded by the `lifecycle:` field in the `# Meta` section of the document body
and in `TRACE` — so the scale does not depend on the capabilities of a specific host.

**Evidence bundle** — a single evidence artifact per gate (tests, logs, screenshots,
CI run), stored in `.archcore/` (`process/evidence`). Evidence is accepted only
if it is verifiable and reproducible ("checking the checker"); format —
`spec-package/evidence-bundle.md`.

## 15. Traceability and Convergence

**Traceability** — a typed graph of links between requirements, decisions, code, and
tests. Link types: `satisfies`, `refines`, `implements`, `verifies`, `derives-from`,
`depends-on`, `mitigates`, `supersedes`. The traceability matrix and *orphan-detect* rules
(a requirement without an implementation, an implementation without a requirement) — in `spec-package/traceability.md`;
the link blast radius is used to estimate the impact of a change.

**Convergence** — a mandatory explicit step between implementation and review/merge: code and
specification are brought into mutual correspondence *before* reaching the main branch.
Checks: every clause of `SPEC.md` is implemented or deferred with a reason; there is no "code outside
the spec"; `TRACE` links are restored; discrepancies are resolved by the `code-wrong`
rule (fix the code) or `spec-wrong` (fix the spec via MCP, with justification). The result is
a record in the evidence bundle. A silent discrepancy between code and spec is not allowed.

## 16. Role contracts and context compilation

**Role contract** — a formal description of a role/subagent: `input`, `output`, `reads`,
`writes`, `may`, `must-not`, `failure behavior`, plane (Knowledge / Orchestration /
Execution / Verification / Delivery). Role contexts: `orchestrator`, `designer`,
`implementer`, `reviewer`, Goldfish persona. Form and directory — `template/contracts/`.
A contract makes the agent's behavior verifiable and the subagent swarm deterministic.

**Context compilation** — explicit assembly of a role's working context by task scope: which
documents to load (`trivial … complex`), in what order, what not to load at all. The agent
declares the line `context: scope=...`. Rules — `template/context/compilation.md`.
The goal is not to drag excess into the context and not to lose normative sources.

## 17. Security, privacy, and licensing

Extension of authority boundaries and tech-enforcement (`spec-package/security-checklist.md`):

- **Secrets** — never read `.env` and files with secrets, do not pass them into prompts;
  a secret found in the diff — `BLOCK`. Configs contain only env references.
- **PII** — processing of personal data must be declared in the spec; an unresolved
  PII issue — `BLOCK`.
- **Licenses and supply chain** — new dependencies are checked for license compatibility
  and provenance; the check is part of the security gate (§4).
- **Authority boundaries** — write tools (production, DB, deploy) and operations
  `commit`/`push`/`merge`/PR — only with explicit user permission.

## 18. Delivery and observation loop (drift)

The lifecycle does not end at merge: operational checks **close back into the
spec**. The `delivery → observe → feedback → drift` scheme (`spec-package/observation-loop.md`):

- **spec-drift** — the code diverged from the spec;
- **observation-drift** — the observed behavior diverged from what is claimed in the spec;
- **temporal-drift** — the spec became stale over time.

Drift is filed as a new specification package (via MCP), not a "quiet" code edit.
The observation gate (§4) checks that the signals declared in the spec are actually captured.

## 19. SDD metrics

The process is measured in order to manage it (`template/metrics/sdd-metrics.md`):

- **trace completeness** — the share of requirements that have an implementation and a check;
- **orphan count** — the number of requirements without an implementation and implementations without a requirement;
- **gate pass rate** — the share of gates passed on the first try;
- **spec churn** — the frequency of changes to an approved spec;
- **rework rate** — the share of work redone after review/convergence;
- **lead time (approved → verified)** — the implementation time after approval;
  the overall cycle time `draft → verified` is a separate indicator, not this metric.

Read-only audit and metric collection — `make audit REPO=/abs/path` or
`python3 template/tools/sdd_audit.py --repo . --trace --metrics`. The report is
advisory: every orphan is either closed or explained in the evidence bundle.
The file-based tool counts TRACE links, orphan requirements/documents, and commits
in documentation roots (`documentation_commits`), but does not compute spec churn,
gate pass rate, rework rate, or lead time. It does not query the MCP graph
and does not perform review of orphan implementations.
Document ID collisions, read/header errors, and invalid explicit roots yield code `2`,
without a partial report. Missing optional auto-roots are acceptable.
