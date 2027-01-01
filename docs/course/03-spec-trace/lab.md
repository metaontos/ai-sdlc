**English** | [Русский](lab.ru.md)

# Lab 03: Specification and traceability

## Goal

Write a `SPEC.md` with `lifecycle:` in its frontmatter and a set of `TRACE` links for a
small feature in the sandbox. Run `sdd_audit.py --trace` to identify and resolve orphan
requirements and acceptance criteria.

## Setup

- Use `$SANDBOX=/tmp/ai-sdlc-sandbox`, a Git repository with the harness installed.
- Run the audit from the kit at `$KIT=<PATH_TO_AI_SDLC>`. The read-only tool requires
  `python3` and uses only the standard library.
- Put the spec in the `docs/spec/` locus, where you can edit the file directly. Create
  documents under `.archcore/` **only** through Archcore MCP. Do not write them directly.

```bash
export SANDBOX=/tmp/ai-sdlc-sandbox
export KIT=<PATH_TO_AI_SDLC>
test -x "$KIT/template/tools/sdd_audit.py" || echo "проверь путь к kit"
```

## Steps

1. Create a directory under the locus and write a `SPEC.md` for the email normalization feature:

   ```bash
   mkdir -p "$SANDBOX/docs/spec/feature-1"
   ```

   Contents of `$SANDBOX/docs/spec/feature-1/SPEC.md`:

   ```markdown
   ---
   id: SPEC-001
   title: Normalize email
   status: draft            # coarse tool status
   lifecycle: review        # exact lifecycle stage
   owner: designer
   created: 2026-10-30
   locus: docs/spec
   ---

   # Problem
   Email addresses arrive in mixed case and may contain surrounding whitespace.

   # Functional requirements

   ## R-001
   The system MUST lowercase email addresses and trim surrounding whitespace.

   ## R-002
   The system MUST reject addresses without an `@` character.

   # Acceptance criteria

   - AC-001 ← R-001: testing `" A@B.RU "` returns `"a@b.ru"`.
   - AC-002 ← R-002: testing `"invalid"` returns an error.

   # Trace links

   - SPEC-001 derives-from ADR-001
   - normalize.py implements R-001
   - test_normalize.py verifies R-001
   ```

   `R-001` and `R-002` are normative (MUST) and testable. Trace links have explicit types.

2. Run the traceability audit:

   ```bash
   python3 "$KIT/template/tools/sdd_audit.py" --repo "$SANDBOX" --trace
   ```

3. Identify the orphans. The expected output is:
   `orphan-требования (3): SPEC-001/AC-001, SPEC-001/AC-002, SPEC-001/R-002`.
   There are four declared items, for a completeness score of `0.25`. `R-001` has
   both `implements` and `verifies` links. `SPEC-001` is not an orphan because it has
   a `derives-from` link. The parser also treats `AC` criteria as verifiable items,
   so they need both links. The symbolic IDs illustrate TRACE; they do not prove
   that anyone ran the tests.

4. Resolve the orphans by adding the missing links at the end of the `Trace links`
   section in `SPEC.md`. Explain any deferred items in the evidence bundle:

   ```markdown
   - validate.py implements R-002
   - test_validate.py verifies R-002
   - normalize.py implements AC-001
   - test_normalize.py verifies AC-001
   - validate.py implements AC-002
   - test_validate.py verifies AC-002
   ```

5. Rerun the audit. Expect `orphan-требования (0): <нет>` and completeness `1.0`:

   ```bash
   python3 "$KIT/template/tools/sdd_audit.py" --repo "$SANDBOX" --trace
   python3 "$KIT/template/tools/sdd_audit.py" --repo "$SANDBOX" --trace --json
   ```

6. Collect metrics (expect `по lifecycle: {'review': 1}`), then check that you can
   limit the scan to one documentation root and run the `make` wrapper:

   ```bash
   python3 "$KIT/template/tools/sdd_audit.py" --repo "$SANDBOX" --metrics
   python3 "$KIT/template/tools/sdd_audit.py" --repo "$SANDBOX" --docs-root docs/spec --trace
   cd "$KIT" && make audit REPO="$SANDBOX"
   ```

7. Record the result in the evidence bundle through MCP, using `process/evidence`
   in the target repository's `.archcore/`:

   ```text
   EVIDENCE: implement
   SPEC: SPEC-001 (lifecycle=review)
   DATE: 2026-10-30
   TRACE
   - orphans: 0; uncovered requirements: 0
   ```

## Expected result

- `$SANDBOX/docs/spec/feature-1/SPEC.md` has frontmatter, including `lifecycle:`,
  and typed links in the Trace links section.
- The first `--trace` run shows three orphans: `SPEC-001/R-002`, `SPEC-001/AC-001`,
  and `SPEC-001/AC-002`. After you add all six links, the next run reports zero
  orphans and a completeness score of 1.0.
- `--metrics` reports counts by `lifecycle`, including `review`.
- `make audit REPO=$SANDBOX` runs without errors from the kit root.

## Completion criteria

- [ ] `SPEC.md` has frontmatter with `id`, `status`, `lifecycle`, `owner`, and `locus`.
- [ ] `R-001` and `R-002` are normative clauses (MUST/SHOULD/MAY) and have IDs.
- [ ] The links are typed (`implements`, `verifies`, `derives-from`).
- [ ] The first `--trace` run finds `R-002` and both `AC` items in `SPEC-001`.
      All orphans are resolved or explicitly deferred with reasons in the evidence bundle.
- [ ] The next `--trace` run reports zero orphans. `--metrics` reads `lifecycle` from the frontmatter.
- [ ] You checked `--json`, `--docs-root`, and `make audit REPO=$SANDBOX`.
- [ ] You did not write files directly under `.archcore/**`.

See [the module](README.md) for theory and [the quiz](quiz.md) to check your understanding.
