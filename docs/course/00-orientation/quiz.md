**English** | [Русский](quiz.ru.md)

# Quiz 00: Orientation

Answer the questions before reading the Answers section.

## Questions

1. What is the difference between the **kit** and the **harness**?
   - A. They are synonyms.
   - B. The kit is the `ai-sdlc` repository with templates; the harness is the rules and configuration installed in a repository.
   - C. The kit is the agent host; the harness is the profile.
   - D. The kit is just `bootstrap.sh`; the harness is just `.archcore/`.

2. What is an AI-SDLC specification?
   - A. A single `SPEC.md` file.
   - B. A set of chat messages.
   - C. A versioned package of related, authoritative artifacts.
   - D. Comments in the code.

3. Name the three kinds of drift and briefly define each one.

4. List the five planes of the AI-SDLC model.

5. Put the nine stages of the AI-SDLC lifecycle in order.
   (`Convergence`, `Intake`, `Verification`, `Planning`, `Discovery`, `Delivery & observation`,
   `Implementation`, `Specification`, `Architecture & design`.)

6. Which stage is mandatory before review or merge, and what happens during it?

7. List the lifecycle statuses of a specification package in order. Which status records rejection?

8. What are the three equivalent entry points, and what do they have in common?

## Answers

1. **B.** The *kit* is the repository with templates and `bootstrap.sh`. The *harness*
   is the rules and configuration installed in a particular repository. Changes to
   `template/` take effect there only after you rerun bootstrap.

2. **C.** The specification is a versioned **package** (`SPEC.md`, `PLAN.md`, `DESIGN.md`/ADR,
   `RESEARCH.md`, `EVIDENCE.md`, `TRACE`) with one owner, a shared lifecycle, and evidence
   for each gate.

3. **Spec drift** means the code diverges from the specification. **Observation drift**
   means observed behavior diverges from what the specification states. **Temporal drift**
   means the specification has become outdated. Record drift in a new package through
   MCP instead of making an undocumented code change.

4. **Knowledge, Orchestration, Execution, Verification, Delivery.**

5. `Intake → Discovery → Specification → Architecture & design → Planning →
   Implementation → Convergence → Verification → Delivery & observation`.

6. **Convergence.** Bring the code and specification into agreement before the change
   lands on the main branch. Implement every clause or document why it was deferred,
   remove or account for code outside the spec, restore `TRACE` links, and resolve
   discrepancies using the `code-wrong`/`spec-wrong` rule.

7. `draft → review → approved → implemented → verified → superseded`. The package can
   move to `rejected` from `approved`, `implemented`, or `verified`. Archcore uses the
   coarser scale `draft`/`accepted`/`rejected`; `lifecycle:` records the exact stage.

8. The **prompt** ([PROMPT.md](../../../PROMPT.md)), **`bootstrap.sh`**, and the **TRAE skill**
   `ai-sdlc-bootstrap`. All three follow the same runbook, [ONBOARDING.md](../../../ONBOARDING.md).
