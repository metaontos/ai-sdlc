**English** | [Русский](lab.ru.md)

# Module 04 - laboratory: security gate, metrics, drift

## Goal

Go through the security/privacy/licensing gate on your own diff in the sandbox, remove the SDD
metrics with a read-only tool and record the drift in the correct form (an artifact, not a “mark in
the chat”).

## Preparation

- Sandbox `$SANDBOX` = `/tmp/ai-sdlc-sandbox` - a git repository with harness applied.
- Kit = `<PATH_TO_AI_SDLC>`.
- In `PATH`: `git`, `python3`, optionally `rg`.

Set variables:

```bash
export SANDBOX=/tmp/ai-sdlc-sandbox
export KIT=<PATH_TO_AI_SDLC>
test -d "$SANDBOX" || { git init -q "$SANDBOX" && git -C "$SANDBOX" commit -q --allow-empty -m init; }
ls "$SANDBOX/.trae" >/dev/null && echo "контур на месте"
```

Read before work: `$KIT/template/spec-package/security-checklist.md`,
`$KIT/template/spec-package/observation-loop.md`, `$KIT/template/metrics/sdd-metrics.md`.

## Steps

1. Create a change in the sandbox and put it in the index to get the diff to check:

   ```bash
   cd "$SANDBOX"
   printf 'def token():\n    return "PLACEHOLDER"\n' > sample.py
   git add sample.py
   git diff --cached
   ```

2. **Secrets.** Run a scanner through the index and find potential secrets:

   ```bash
   git diff --cached | rg -i 'api[_-]?key|secret|token|password' || true
   ```

   If the real value found is `BLOCK`: remove it, leaving only a reference to the environment
   variable.

3. **PII.** Checklist items: whether categories of personal data are defined, basis for processing,
   storage period; Is PII included in logs/metrics/errors? Mark the result for each item.

4. **Licenses and supply chain.** Check the new dependent package (if any) for license
   compatibility and version fixation (lock file). Example (check with stack):

   ```bash
   cd "$SANDBOX"
   # npx license-checker --summary   # for Node projects
   # uv pip list --format=json | jq 'length'   # for Python projects
   ```

5. **Authority boundaries.** Confirm: no irreversible operations (production/DB/deploy) without
   explicit permission; the agent did not rule the rules/CI bypassing the gate.

6. **Result gate.** Collect the `security:` section of the evidence bundle using the
   `$KIT/template/spec-package/evidence-bundle.md` format (fields `secrets`, `licenses`, `privacy`,
   and also `OPEN ITEMS`, if something is not checked, with the reason):

   ```text
   EVIDENCE: security
   SECURITY
   - secrets: none; licenses: ok; privacy: does not affect PII
   OPEN ITEMS
   - SBOM not captured: no scanner available in the sandbox
   ```

7. **Metrics.** Remove read-only metrics and sandbox traceability:

   ```bash
   cd "$KIT"
   python3 template/tools/sdd_audit.py --repo "$SANDBOX" --trace --metrics
   ```

   Record trace completeness, orphan requirements/documents, and number of documentation commits.
   This tool does not calculate Spec churn: the packet history after `approved` is needed. `gate
   pass rate`/`rework rate`/`lead time` require a gate log and are removed manually.

8. **Drift registration.** Select one type of drift (spec-drift / observation-drift /
   temporal-drift) that could arise from your change, and format it as a **drift record**: a new
   package (or `update_document` with justification), and the old one - `superseded` with a
   `supersedes` connection. Write to `.archcore/` only through Archcore MCP, not direct file-write.

9. Remove temporary artifact from index:

   ```bash
   cd "$SANDBOX"
   git restore --staged sample.py && rm -f sample.py
   ```

## Expected result

- Passed (or reasonably stopped) security-gate with the `security:` section fixed.
- The captured metrics values: trace completeness and orphan count, not directly, but with an
  explanation of the source.
- A drift entry framed as a package/communication rather than a silent code edit.

## Readiness criteria

- [ ] Secrets are verified by index; when found, removed from the diff (`BLOCK` is not suppressed).
- [ ] PII items are checked; licenses/versions checked or marked `OPEN ITEMS` with reason.
- [ ] The `security:` section of the evidence bundle is compiled according to the format.
- [ ] `sdd_audit.py --trace --metrics` is running, values are written out.
- [ ] It is indicated which metrics the tool does not consider and why.
- [ ] The drift is framed as an artifact with the connection `supersedes`; The ban on direct
      file-write in `.archcore/` has been observed.
- [ ] Temporary files are not left in the sandbox.
