**English** | [Русский](README.ru.md)

# Course: adopting AI-SDLC

A hands-on course on the portable `ai-sdlc` kit: how to apply the harness to a target
repository, run a change through the standard cycle, and evolve the kit itself. The course is aimed
at **two roles** and is built from **modules, labs, and self-checks**.

The source of facts is the kit itself (`<PATH_TO_AI_SDLC>`), not this course:
the materials link to canonical files rather than duplicating them. The theory is in
[docs/methodology/sdd-methodology.md](../methodology/sdd-methodology.md) and in the brief
[METHODOLOGY.md](../../METHODOLOGY.md).

## Who this is for

| Role | What they do | What they take |
|---|---|---|
| **Operator** | applies the harness to target repositories, runs changes through the SDD cycle, observes the gates | modules 00 → 01 → 02 → 03 → 04 + capstone |
| **Contributor** | evolves the kit itself: edits templates, adds a host adapter or profile | modules 00 → 01 → 02 → 03 → 04 → 05 + capstone |

The modules are linearly dependent: each next one builds on the previous. The operator's minimal
route is 00–04; the contributor additionally completes 05.

## Module format

Modules 00–05 are a `NN-<topic>/` directory of three files:

- `README.md` — theory: learning objectives, prerequisites, lessons, key artifacts, typical mistakes;
- `lab.md` — lab: a step-by-step scenario on the sandbox + readiness criteria;
- `quiz.md` — self-check: questions with an “Answers” section.

The [06 Capstone](06-capstone/README.md) module is structured differently: it is not a lesson but an
end-to-end project, so it contains a single `README.md` with the assignment, readiness criteria, and
a rubric — without `lab.md` and `quiz.md`.

The single course sandbox is the git repository `$SANDBOX=/tmp/ai-sdlc-sandbox`. All labs
work with it; the kit is `$KIT=<PATH_TO_AI_SDLC>`.

## Table of contents

| # | Module | About | Role |
|---|---|---|---|
| 00 | [Orientation](00-orientation/README.md) | why SDD, the AI-SDLC model (planes, stages, gates), the anatomy of the kit, recon | both |
| 01 | [Installing the harness](01-install/README.md) | `bootstrap.sh`, idempotency, the host layer, `archcore init`, verification | both |
| 02 | [The working cycle](02-workflow/README.md) | the SDD lifecycle (`intake → … → delivery`), design gate (Goldfish), plan gate, convergence, evidence | both |
| 03 | [Specification package and traceability](03-spec-trace/README.md) | the `SPEC/PLAN/DESIGN/RESEARCH/EVIDENCE/TRACE` package, statuses, relations, `sdd_audit.py` | both |
| 04 | [Gates, security, and observability](04-governance/README.md) | nine gates, security/privacy/licensing, role contracts, the observation loop, metrics | both |
| 05 | [Evolving the kit](05-contribute/README.md) | the single owner of templates, a new host adapter, profiles and playbooks, safely editing the core | contributor |
| 06 | [Capstone](06-capstone/README.md) | an end-to-end project: the full harness from recon to observation | both |

A one-page digest of commands, tokens, fields, and tables — [cheat-sheet.md](cheat-sheet.md).

## Learning routes

### The “Operator” route

Goal — to confidently adopt the harness and run a task to merge without violating the gates.

1. [00 Orientation](00-orientation/README.md) + the recon lab.
2. [01 Install](01-install/README.md) + the harness installation lab.
3. [02 Working cycle](02-workflow/README.md) + the cycle lab.
4. [03 Package and traceability](03-spec-trace/README.md) + the package lab.
5. [04 Gates and observability](04-governance/README.md) + the gates lab.
6. [06 Capstone](06-capstone/README.md) — part A (an end-to-end run of a change).

### The “Contributor” route

Goal — to safely change the process templates themselves while preserving portability and idempotency.

1. Complete the operator route (00–04) — a contributor must understand the process from the inside.
2. [05 Evolving the kit](05-contribute/README.md) + the host adapter and profile lab.
3. [06 Capstone](06-capstone/README.md) — part B (extending the kit).

## How to check yourself

- After each module — `quiz.md` (answer before looking at the “Answers” section).
- After each lab — the readiness criteria at the end of `lab.md`.
- An end-to-end quality check of the harness and the kit:

```bash
make -C "$KIT" verify                       # idempotency of the rollout
make -C "$KIT" lint                         # shellcheck (if installed)
make -C "$KIT" audit REPO="$SANDBOX"        # read-only traceability/metrics
```

## Invariants that must not be violated

- Process edits — only in the kit's `template/`; the target repository receives the changes
  by running `bootstrap.sh` (idempotently).
- Code is not changed until the plan is approved; before merge the **convergence** stage is mandatory.
- `commit` / `push` / `merge` / PR / deploy — only with explicit user permission.
- Secrets and `.env` are not read and do not end up in prompts, logs, or the MCP config.

Glossary and rationale — in [METHODOLOGY.md](../../METHODOLOGY.md) and
[the methodology](../methodology/sdd-methodology.md).
