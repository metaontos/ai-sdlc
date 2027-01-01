**English** | [Русский](README.ru.md)

# Module 00: Orientation

This module introduces the portable `ai-sdlc` kit: why SDD matters, how the AI-SDLC model
works, and what the kit contains. It covers theory and read-only reconnaissance (recon).
You will install the harness in the next module.

## Learning objectives

- Explain what goes wrong when an agent works without a specification and recognize spec drift.
- Describe the AI-SDLC model: five planes, nine stages, a lifecycle status scale, and nine gates.
- Distinguish the **kit** from the **harness**.
- Identify the contents of the kit root and `template/`.
- Describe the three equivalent entry points and explain how `template/hosts/` keeps the kit agent-agnostic.
- Perform read-only recon on a target repository.

## Prerequisites

- Read access to the kit repository at `<PATH_TO_AI_SDLC>`.
- Git and basic command-line skills.
- Familiarity with Git repositories, READMEs, and lint and test rules.
- No additional dependencies such as `archcore` or `python3` are needed for this module.
  Installation begins in [Module 01](../01-install/README.md).

## Lesson 1: Why SDD

Without a specification, the agent plans changes informally. The intent is undocumented,
the scope is unclear, and there is nothing to verify the result against. The methodology
describes this as a missing hierarchy of sources of truth: the agent cannot tell which
requirement is authoritative or demonstrate which requirement the implementation satisfies.

Specification-Driven Development (SDD) addresses this by turning intent into a
**managed artifact**. In AI-SDLC, the specification is a **versioned package of related,
authoritative artifacts**, not a single file. It has one owner, a shared lifecycle, and an
evidence bundle for each gate. The package (`template/spec-package/`) contains `SPEC.md`, `PLAN.md`,
`DESIGN.md`/ADR, `RESEARCH.md`, `EVIDENCE.md`, `TRACE`.

The main risk is **spec drift**: the code and the specification no longer agree. The
methodology distinguishes three kinds of drift ([METHODOLOGY.md](../../../METHODOLOGY.md), §18):

- **spec-drift**: the code diverges from the specification.
- **observation-drift**: observed behavior diverges from the behavior stated in the specification.
- **temporal-drift**: the specification becomes outdated over time.

Do not fix drift with an unrecorded code change. Open a new specification package through
MCP and address the discrepancy between documentation and code explicitly.

Sources: [README.md](../../../README.md), [METHODOLOGY.md](../../../METHODOLOGY.md) (§14, §18).

## Lesson 2: The AI-SDLC model

**Five planes.** Every role or subagent contract belongs to exactly one of these planes
([METHODOLOGY.md](../../../METHODOLOGY.md), §16):

| Plane | Responsibility |
|---|---|
| Knowledge | Authoritative knowledge: specifications, ADRs, rules, and context |
| Orchestration | Planning, document routing, and triage |
| Execution | Implementing changes |
| Verification | Review, gates, evidence, and traceability |
| Delivery | Rollout, CI, and observation |

**Nine lifecycle stages:**

```text
Intake → Discovery → Specification → Architecture & design → Planning →
Implementation → Convergence → Verification → Delivery & observation
```

**Convergence** is mandatory before review or merge. Bring the code and specification
into agreement before the change lands on the main branch (see §15 of the methodology).

**Lifecycle statuses** for the package and each document:

```text
draft → review → approved → implemented → verified → superseded
                     │            │            │
                     └────────────┴────────────┴──► rejected
```

Archcore uses a coarser scale (`draft`/`accepted`/`rejected`). Record the exact stage in
the `lifecycle:` field in the document's `# Meta` section and in `TRACE`.

**Nine gates** mark points where the agent must stop. See
[Module 04](../04-governance/README.md) for details:

1. design gate; 2. spec approval gate; 3. plan gate; 4. convergence gate; 5. review gate;
6. security/privacy/licensing gate; 7. approval gate (commit/push/merge/PR/deploy);
8. CI gate; 9. observation gate.

Source: [METHODOLOGY.md](../../../METHODOLOGY.md) (§4, §14–§18).

## Lesson 3: What the kit contains

**Kit and harness.** The *kit* is the `ai-sdlc` repository with its templates and
`bootstrap.sh`. The *harness* is the set of rules and configuration installed in a
specific repository (see the terminology in [METHODOLOGY.md](../../../METHODOLOGY.md)).

**Kit root** (see the inventory in [README.md](../../../README.md)):

```text
README.md         Kit overview
METHODOLOGY.md    Portable process handbook
ONBOARDING.md     Agent runbook: recon → params → apply → archcore init → verify
PROMPT.md         Ready-to-use prompt for a new chat
CHECKLIST.md      Acceptance criteria for a repository installation
DECISIONS.md      Baseline decisions for the process core
bootstrap.sh      Idempotent harness installation
Makefile          Wrappers: help / bootstrap / dry-run / verify / audit / lint
template/         Templates: rules, hosts, spec-package, contracts, context, metrics, …
```

**Agent-agnostic design.** The process core is independent of the host. The adapter in
`template/hosts/<NAME>/`, selected with `--host`, determines the layout. TRAE is the
reference adapter; `codex`, `opencode`, and `pi` have status `verify` (see
[template/hosts/README.md](../../../template/hosts/README.md)).

**Three equivalent entry points** (see Quick Start in [README.md](../../../README.md)):

1. **Prompt:** paste [PROMPT.md](../../../PROMPT.md) into a new chat in the target repository.
2. **Script:** run `bootstrap.sh` with `--repo`.
3. **TRAE skill:** copy `template/skill/ai-sdlc-bootstrap` to `~/.trae/skills/`.

All three entry points follow the same runbook, [ONBOARDING.md](../../../ONBOARDING.md).

## Key artifacts

| Artifact | Path | Purpose |
|---|---|---|
| Kit overview | [README.md](../../../README.md) | Contents, entry points, and phases |
| Handbook | [METHODOLOGY.md](../../../METHODOLOGY.md) | Planes, stages, gates, and layers |
| Runbook | [ONBOARDING.md](../../../ONBOARDING.md) | Adoption steps |
| Prompt | [PROMPT.md](../../../PROMPT.md) | Entry point 1 |
| Checklist | [CHECKLIST.md](../../../CHECKLIST.md) | Acceptance criteria |
| Bootstrap | [bootstrap.sh](../../../bootstrap.sh) | Entry point 2 |
| Hosts | [template/hosts/README.md](../../../template/hosts/README.md) | Agent-agnostic design |
| Core rules | [template/rules/sdlc-core.md](../../../template/rules/sdlc-core.md) | `alwaysApply` rule |

## Common mistakes

- **Confusing the kit with the harness.** Changes to `template/` do not update existing
  installations. Run `bootstrap.sh` again.
- **Treating the specification as one file.** It is a package of artifacts with a shared lifecycle.
- **Resolving spec drift silently.** Record discrepancies in a specification package
  instead of patching the code without documenting the change.
- **Tying the process to TRAE.** The host adapter owns the layout; the core is agent-agnostic.
- **Starting with installation.** Do recon in this module, then install in Module 01.
