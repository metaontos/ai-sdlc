**English** | [Русский](README.ru.md)

# Module 02 - Operating cycle (SDD + gate life cycle)

The module describes the mandatory cycle of the agent working on a change in the repository with
the applied harness: `intake → discovery → spec → design → plan → implementation → convergence →
verification → delivery` and nine gate points at which the agent must stop.

Process theory - [METHODOLOGY.md](../../../METHODOLOGY.md) (§3–§4, §10, §14–§15). The rules that
the agent reads in the target repository are sdlc-core and sdlc-gates.

## Learning Objectives

After the module you will be able to:

- declare `scope` and `context` as one line and classify the task according to the triage table;
- explain why a design gate is needed (Goldfish review) and how group read-only personas works;
- distinguish between design gate and review gate (`egm-review` versus review-skill host agent);
- understand why the code is not changed until the plan is approved;
- conduct convergence and understand how it differs from review;
- collect the evidence bundle as mandatory evidence at the gate.

## Prerequisites

- Completed Module 01 (harness installation; there is `.trae/` in the sandbox).
- There is a sandbox - a git repository where harness (`$SANDBOX=/tmp/ai-sdlc-sandbox`) is used.
- A triage-skill host agent and, for design gate, a tool for isolated subagents are available.
- You are guided by the [ canonical specification package
  ](../../../template/spec-package/README.md).

## Lesson 1. Triage and scope

Before any task that changes the code, the agent loads the triage-skill of the host agent (the name
is given by the adapter) and declares the classification line:

```text
triage: scope=<trivial|small|standard|complex|debug|vague|onboard>, loading=<skills>
```

If a change affects multiple modules or repositories, `topology=multi-module` is added. The `scope`
table determines which skills are connected (all from the file
[sdlc-core.md](../../../template/rules/sdlc-core.md); below is the correspondence):

| scope | Signal | What is connected |
| --- | --- | --- |
| `vague` | problem space is not defined | `design` |
| `trivial` | typo, renaming, docs only, ≤1 line, clean question | — |
| `small` | one function, one file, ≤50 LOC, or tests only | `tdd` |
| `standard` | feature or source code change | `design`, `plan`, `tdd`, `review` |
| `complex` | new system, ≥5 tasks, parallel edits | `design`, `plan`, `worktree`, `subagents`, `review`, `ship` |
| `debug` | broken, regression, failing test | `debug` |
| `onboard` | existing project without technical spec | `onboard` |

Rule: **if several scopes are suitable, choose the smaller one**. “feature change” is a change in
the public contract; “source code” - code/scheme/config that changes behavior; docs, tests,
examples, CI and tuning are not included in this.

The second mandatory line records the collected context under scope (rules -
[context/compilation.md](../../../template/context/compilation.md)):

```text
context: scope=<x>, sources=[.archcore/SPEC-12, ADR-3, docs/spec/...], graph=on|off
```

The context is selected **under scope**, and not “just in case”; extra context blurs the
requirements, missing context gives rise to guesswork. `.env` and secrets never get into context.

## Lesson 2. Design and Goldfish design gate

For `standard`/`complex`, the first stage is design: the specification is assembled as a package
via Archcore MCP in `.archcore/`. Before it is approved, there is a **mandatory design gate** -
skill `egm-review` (Goldfish review).

- group **read-only** subagents with defined personas is launched **in parallel**: `egm-zoom-out`,
  `egm-comprehension`, `egm-critic`, `egm-readiness` (`template/agents/egm-*.md` in the target
  repository is `{{NEUTRAL_ROOT}}/agents/`).
- Each subagent sees **exactly two artifacts**: the absolute path to the spec file and the person
  file. No dialogue history, no code, no other personas - **zero context**.
- Subagents read the raw file spec read-only; findings are returned to the calling agent.
- Finding format: `[BLOCK|FIX|NIT] <spec section> - <finding> - <rationale>`. `BLOCK` are closed until
  the spec is approved; `FIX`/`NIT` - closed or explicitly postponed.
- The report is written **only** by the orchestrator (Elephant) in `.archcore/` via MCP
  (`create_document`, `type: research`, `directory: process/reviews`). Direct file-write in
  `.archcore/**` is prohibited.
- **Fail-first:** if the subagent launch tool is not available (or there are no specs/personas) -
  the work **stops**, the review is not replaced by reasoning in the general context.

Person contract: personas do not mix focuses, do not read the code, do not write to `.archcore/`
(see [contracts/README.md](../../../template/contracts/README.md), role `egm-persona`).

## Lesson 3. Plan gate and approval

After closing the `BLOCK` spec is approved by the user (spec approval gate, status `review →
approved`), then a plan is built - `PLAN.md` to `.archcore/` via Archcore MCP.

Plan gate: **before more than one file can be changed, there must be a plan** approved by the user.
Key rule of the cycle: **the code does not change until the plan is approved**.

Volume difference:

- `standard` — `design → design gate → spec approval → plan → plan approval → tdd/debug →
  convergence → review → ship`;
- `complex` - the same plus `worktree` and `subagents`; with several parallel edits, `ship` is
  added; larger plan (decomposition into ≥5 tasks).

For `trivial`/`small` design and plan are skipped - straight to `tdd`.

## Lesson 4. Implementation and Convergence

Implementation is proceeding according to the approved plan in the cycle `tdd`/`debug`. Between
implementation and review/merge there is a **required explicit step - convergence** (stage 7 of the
package life cycle, see [spec-package/README.md](../../../template/spec-package/README.md)).

Convergence checks:

- each `SPEC.md` clause is either realized or explicitly deferred with a reason;
- there is no “code outside the spec” - every significant branch of code corresponds to a clause;
- `TRACE` connections restored (no orphan requirements and orphan implementations);
- discrepancies are resolved according to the rule `code-wrong` (we edit the code) or `spec-wrong`
  (we edit the spec via MCP, with justification);
- The package document statuses have been raised to `implemented`.

The result of convergence is **entry in the evidence bundle**: a list of discrepancies and how each
one is closed. Silent discrepancies between code and spec are not allowed. Convergence does not
replace review: it brings together code and spec, and review independently checks the
implementation.

## Lesson 5. Review, evidence and ship

Review gate - review-skill of the host agent (**post-code**), launched by the reviewer **against
the branch** (diff), and not against the intent. Checks: (1) code and quality - spec match,
lint/format/typecheck, tests, edges, security, scope; (2) compliance with canonical documents -
comparison of the branch against `.archcore/` in both directions: `code-wrong` / `spec-wrong`; (3)
structural check (Graphify or explicit fallback grep with a caveat in the report).

Report format: `BLOCK` (cannot merge) / `FIX` (correct before merging) / `NIT` (trifle). `BLOCK`
close before merge; `FIX` - closed or clearly postponed with a reason. The reviewer does not edit
the code as part of the review and does not approve it without an evidence bundle.

**Evidence bundle** is required at design/implement/review/security/release. This is a single
artifact of evidence at the gate (tests, lint, assembly, CI-run, manual checks, traceability,
security), stored in `.archcore/` (`process/evidence`) via MCP, format -
[evidence-bundle.md](../../../template/spec-package/evidence-bundle.md). Evidence is accepted only
if it is reproducible and obtained **not by the same action** that is being verified (“verifier’s
verification”); lack of required proof = gate failed.

Next - ship, but **approval gate** is not bypassed: `commit`/`push`/`merge`/PR/deploy are performed
**only with the explicit permission of the user** (see
[sdlc-gates.md](../../../template/rules/sdlc-gates.md)).

## Key artifacts and links

| Artifact/theme | File in kit |
| --- | --- |
| Mandatory workflow and triage | [template/rules/sdlc-core.md](../../../template/rules/sdlc-core.md) |
| Gate scenarios (design...observation) | [template/rules/sdlc-gates.md](../../../template/rules/sdlc-gates.md) |
| Cycle and Goldfish review | [METHODOLOGY.md](../../../METHODOLOGY.md) §3–§4, §10 |
| Skill Goldfish review (design gate) | [template/skill/egm-review/SKILL.md](../../../template/skill/egm-review/SKILL.md) |
| Compiling the context | [template/context/compilation.md](../../../template/context/compilation.md) |
| Specification package and convergence | [template/spec-package/README.md](../../../template/spec-package/README.md) |
| Evidence bundle | [template/spec-package/evidence-bundle.md](../../../template/spec-package/evidence-bundle.md) |
| Role contracts | [template/contracts/README.md](../../../template/contracts/README.md) |
| Next module | [../03-spec-trace/README.md](../03-spec-trace/README.md) |

## Common mistakes

- **Skip triage** and start changing the code without the line `triage:` and `context:`.
- **Choose a larger scope** where a smaller one fits (the rule is smaller).
- **Replace the Goldfish review with reasoning** in the general context, when there is no subagent
  tool (correctly - stop).
- **Change the code before the plan is approved** or write a spec for the code silently.
- **Mix design gate and review gate**: `egm-review` - pre-code, review spec; review-skill of the
  host agent - post-code, review of the implementation before merging.
- **Skip convergence** and go to review with divergence code↔spec.
- **Consider “everything works” as evidence**: without evidence bundle gate is not passed.
- **Make commit/push/merge/PR/deploy** without explicit user permission.
