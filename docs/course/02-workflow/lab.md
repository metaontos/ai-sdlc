**English** | [Русский](lab.ru.md)

# Laboratory work - Module 02

## Goal

Take a small `standard` feature through the full cycle in a sandbox: `intake → spec → design →
design gate → approval → plan → implementation → convergence → verification`. Record the
`triage:` and `context:` lines and assemble the evidence bundle.

## Preparation

- Sandbox: `$SANDBOX=/tmp/ai-sdlc-sandbox` - git repository with applied harness.
- Check that the rules and specification package are available:

```bash
export SANDBOX=/tmp/ai-sdlc-sandbox
test -d "$SANDBOX/.trae" && echo "контур на месте"
test -d "$SANDBOX/.trae/ai-sdlc/spec-package" && echo "spec-package на месте"
test -d "$SANDBOX/.archcore" && echo ".archcore готов"
```

- Define a trivial feature that changes the source code, for example: “function
  `normalize_email(x)` converts the address to lowercase and trims spaces.”
- Kit: `<PATH_TO_AI_SDLC>`.

## Steps

1. **Triage.** State the problem and declare the classification. The source code in one module will
   change → `standard`; declare skills `design, plan, tdd, review`:

   ```text
   triage: scope=standard, loading=design,plan,tdd,review
   ```

2. **Context.** Collect the context under scope and declare the line (by
   `../../../template/context/compilation.md`):

   ```text
   context: scope=standard, sources=[.archcore/SPEC-001, docs/spec/...], graph=off
   ```

3. **Design → spec.** Via Archcore MCP (`create_document`, `type: spec`) create `SPEC.md` in
   `.archcore/` as `draft` with one clause:

   ```text
   ## R-001
   The system MUST lowercase email addresses and trim surrounding whitespace.
   ```

   There should be no direct file write to `.archcore/*.md`.

4. **Design gate.** Run `egm-review`: group read-only personas (`egm-zoom-out`, `egm-comprehension`,
   `egm-critic`, `egm-readiness`). Each receives only the path to the spec and its assigned persona.
   Collect findings `[BLOCK|FIX|NIT]` and write a report to `.archcore/` (`type: research`,
   `directory: process/reviews`). If the subagent tool is not available - **stop**, do not replace
   the review with reasoning.

5. **Close `BLOCK`.** Wait until there is no `BLOCK` left; `FIX`/`NIT` either close or explicitly
   postpone with a reason.

6. **Spec approval gate.** Obtain explicit approval of the spec by the user; package status `review
   → approved`, the exact step is recorded by the `lifecycle: approved` field.

7. **Plan gate.** Via MCP, create `PLAN.md` in `.archcore/` with tasks and acceptance; get explicit
   approval of the plan. Until this point, do not change the code.

8. **TDD.** Write a test and implementation according to plan, raise the status to `implemented`:

   ```bash
   cd "$SANDBOX"
   printf '%s\n' 'def normalize_email(x): return x.strip().lower()' > normalize.py
   printf '%s\n' 'from normalize import normalize_email' \
                 'def test_norm(): assert normalize_email(" A@B.RU ") == "a@b.ru"' > test_normalize.py
   python3 -m pytest -q
   ```

9. **Convergence.** Reconcile the code and the spec: implement each clause or document why it was
   deferred, and make sure no code falls outside the spec. Restore `TRACE` links by adding
   `normalize.py implements R-001` and `test_normalize.py verifies R-001` to the Trace links section
   of `SPEC.md`. Resolve discrepancies as `code-wrong` or `spec-wrong` and record the result in
   the evidence bundle.

10. **Review gate.** Run the review-skill of the host agent against the branch: code and quality,
    compliance with `.archcore/` in both directions, structural check. Expected report -
    `BLOCK`/`FIX`/`NIT`; `BLOCK` close.

11. **Evidence bundle.** Create an entry in `.archcore/` (`process/evidence`):

    ```text
    EVIDENCE: implement
    SPEC: SPEC-001 (lifecycle=implemented)
    DATE: <YYYY-MM-DD>
    CHECKS
    - tests: python3 -m pytest -q → 1 passed
    TRACE
    - orphans: 0; uncovered requirements: 0
    SECURITY
    - secrets: none; licenses: ok; privacy: none
    OPEN ITEMS
    - review gate: BLOCK findings resolved; FIX findings deferred with reasons
    ```

12. **Approval gate.** `commit`/`push`/`merge`/PR/deploy - **only** with the explicit permission of
    the user. Stop without permission.

## Expected result

- The dialogue log contains the lines `triage: scope=standard, ...` and `context: scope=standard,
  ...`.
- In `.archcore/` the following were created: spec (`spec`), Goldfish report (`research`,
  `process/reviews`), plan (`plan`), evidence bundle (`evidence`, `process/evidence`).
- The spec goes through `draft → review → approved → implemented`, with the current stage recorded
  in `lifecycle:`. `SPEC.md` contains `implements` and `verifies` links for `R-001`.
- The code and test are written only after the plan is approved. The evidence bundle is complete.

## Readiness criteria

- [ ] The lines `triage:` and `context:` are declared with the correct scope.
- [ ] The spec was created via MCP, with no direct writes to `.archcore/**`.
- [ ] `egm-review` ran with isolated personas, and its report was saved in `.archcore/`.
- [ ] All `BLOCK` findings were resolved before spec approval, and approval was recorded.
- [ ] `PLAN.md` was created and approved before the first code edit.
- [ ] The test covers the implementation and passes.
- [ ] Convergence is complete; discrepancies were resolved as `code-wrong` or `spec-wrong`.
- [ ] The host agent's review skill ran against the branch; findings were resolved or deferred
      with a reason.
- [ ] Evidence bundle is complete and reproducible (commands + result).
- [ ] `commit`/`push`/`merge` were not executed without explicit user permission.

Analysis of the topic - in [README.md](README.md), self-test - in [quiz.md](quiz.md).
