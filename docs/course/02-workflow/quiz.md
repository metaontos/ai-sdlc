**English** | [Русский](quiz.ru.md)

# Quiz 02: The working cycle

Answer the questions before consulting the Answers section. The questions follow
[the module](README.md) and [METHODOLOGY.md](../../../METHODOLOGY.md).

## Questions

1. What line do you declare before a task that changes code? What values can `scope` take?

2. Are fixing a typo in a README and renaming a local variable `trivial` or `small`
   changes? Which skills are loaded in each case?

3. A change affects a module's public contract in one repository. Which scope applies,
   and which skills are loaded?

4. Should you choose the larger scope when more than one classification fits? Explain why.

5. What is the Goldfish design gate? Who participates, and what does each subagent see?

6. How does `egm-review` differ from the host agent's review skill? When does each run,
   and what does it review?

7. Why must the plan be approved before code changes, and what does the plan gate require?

8. What does convergence check? How does it differ from review? How do you resolve discrepancies?

9. What happens if the isolated subagent tool is unavailable at the design gate?

10. Is it enough to say that everything works to pass a gate? Why or why not?

## Answers

1. Declare `triage: scope=<trivial|small|standard|complex|debug|vague|onboard>, loading=<skills>`;
   add `topology=multi-module` for multiple modules or repositories. The declaration
   lists the allowed `scope` values. Also record
   `context: scope=<x>, sources=[...]`.

2. Both are `trivial`: renames, documentation-only edits, and standalone questions
   fall into this category. `trivial` loads no skills. `small` covers a single function
   or file of at most 50 lines, or tests only, and loads `tdd`.

3. A public contract change is a feature change in the `standard` scope. It loads
   `design`, `plan`, `tdd`, and `review`. Parallel changes in multiple modules would
   make it `complex`, which adds `worktree`, `subagents`, and `ship`.

4. No. Triage requires you to **choose the smaller scope when several fit**.
   A larger scope loads unnecessary context and introduces extra gates.

5. Goldfish is a mandatory pre-code design gate for `standard` and `complex` changes.
   The `egm-review` skill runs four read-only reviewer personas: `egm-zoom-out`,
   `egm-comprehension`, `egm-critic`, and `egm-readiness`. Each receives exactly two
   inputs: the path to the spec file and its own persona. It receives no history,
   code, or other personas.

6. `egm-review` runs **before coding** and reviews the **specification** before approval
   (design gate). The host agent's review skill runs **after coding** and reviews the
   **implementation** on the branch before merge (review gate). Goldfish does not read code.

7. Before changing more than one file, the plan gate requires a user-approved `PLAN.md`
   in `.archcore/`. **Do not change code before plan approval** so that implementation
   follows the agreed plan.

8. Convergence is mandatory after implementation and before review or merge. Each
   clause in `SPEC.md` must be implemented or explicitly deferred with a reason,
   no code may fall outside the spec, and `TRACE` links must be restored. Resolve
   discrepancies as `code-wrong` (fix the code) or `spec-wrong` (justify and update
   the spec through MCP), then move the statuses to `implemented`. Review independently
   checks the implementation against the branch. Convergence does not replace review.

9. **Stop work** under the fail-first rule. Do not substitute reasoning in the shared
   context for the review (see the `egm-review` prerequisites).

10. No. An **evidence bundle**, not an agent's assertion, confirms completion. Missing
    required evidence means **the gate has not passed**, even if everything appears to
    work. Evidence must be reproducible and cannot come from the same action it checks.
