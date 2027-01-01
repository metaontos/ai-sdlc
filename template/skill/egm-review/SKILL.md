---
name: egm-review
description: Pre-code Goldfish review of a specification — a swarm of zero-context read-only persona subagents returns BLOCK/FIX/NIT and a report in .archcore/. Apply before approving a spec for standard/complex changes.
---

# Goldfish Review (EGM)

Pre-code design review of a specification by a swarm of isolated read-only persona subagents.
Each subagent sees **only** the spec file and its own persona — no conversation history,
no code, no other personas.

This is a port of the unique Elephant-Goldfish Model (Google) layer. Full EGM is **not** ported:
the `brainstorm`/`draft` phases overlap with the design/plan stages of the SDLC process and Graphify.

## Boundaries

- `egm-review` — **pre-code**: review of the spec before it is approved (design gate).
- the host's review-skill — **post-code**: review of the implementation before merge (review gate).
- Code is not read or discussed in a Goldfish review.

## Preconditions (fail-first)

1. The harness has an available tool for launching subagents (isolated context). None — **STOP**,
   do not substitute the review with reasoning in the shared context.
2. There is a path to a spec document in `.archcore/` (`.archcore/**/*.spec.md`). None — **STOP**.
3. The persona files `{{NEUTRAL_ROOT}}/agents/egm-*.md` exist. None — **STOP**.

## Personas

Files: `{{NEUTRAL_ROOT}}/agents/`

| Persona | Focus |
|---|---|
| `egm-zoom-out.md` | place in the system, invariants, scope boundaries, dependencies |
| `egm-comprehension.md` | clarity and completeness of the contract, hidden assumptions |
| `egm-critic.md` | false assumptions, counterexamples, edge cases, contradictions |
| `egm-readiness.md` | verifiability, failure behavior, readiness for plan |

## Steps

1. Determine the absolute path to the spec file. If there are several specs — ask the user
   which one to review (one spec = one run).
2. For **each** persona, launch a separate read-only subagent. All — **in parallel**.
   Pass the subagent exactly two artifacts:
   - the absolute path to the spec file;
   - the contents of the persona file.
   Nothing else: no dialogue history, no code, no list of the other personas, no output of other reviews.
3. The subagent reads the given raw spec file **read-only** — a separate permission for the
   Goldfish persona. The file auditor has its own limited read-only exception;
   it does not extend the persona's context. Writing is forbidden: the subagent only returns findings.
4. Collect the answers. Format of each finding:
   `[BLOCK|FIX|NIT] <spec section> — <substance> — <why>`.
5. Aggregate: remove duplicates, sort `BLOCK` → `FIX` → `NIT`, keep the source persona.
6. **The single writer is this agent (Elephant).** Write the report to `.archcore/`
   via the Archcore MCP `create_document`:
   - `type: research`, `directory: process/reviews`, `status: draft`;
   - `filename`: required for `create_document` — lowercase-kebab (`^[a-z0-9]+(-[a-z0-9]+)*$`),
     e.g. `goldfish-review-<spec-id>`; the server rejects a name like `SPEC-1`;
   - `title`: `Goldfish review: <spec title>`;
   - in the body — a per-persona summary and the final list of findings.
   Direct file-write to `.archcore/**` is forbidden.
7. Return a summary and verdict to the user:
   - there is a `BLOCK` → the specification is **not approved**, return to `design`;
   - only `FIX`/`NIT` → the specification may be approved with the FIX explicitly recorded.

## Constraints

- One run — one spec; a repeat run after edits is allowed.
- Personas do not overlap in focus: do not mix roles in one subagent.
- The report is a process artifact, not part of the spec: do not rewrite the spec, only findings.
