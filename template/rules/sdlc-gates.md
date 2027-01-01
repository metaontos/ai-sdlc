---
description: AI-SDLC gates rules — apply when planning a change, convergence, review before merge, release/deploy
globs:
alwaysApply: false
---

# SDLC Gates

## When to apply

- A request to "plan a change / build a feature / implement X".
- A request to "reconcile code and spec / conduct a review / check the code" before merge.
- A request to "prepare for release / do a deploy".

## Gates

1. **Design gate:** for `standard`/`complex`, before spec approval, run the Goldfish review
   (skill `egm-review`) — a swarm of read-only subagent personas. The research report must
   exist in `.archcore/` (through Archcore MCP). Findings of level `BLOCK` are closed
   before moving to the plan gate; if the subagent tool is unavailable — the review is not replaced by
   reasoning in the shared context, and work stops.
2. **Spec approval gate:** the specification is approved by the user; the package status
   `review → approved` (see `{{NEUTRAL_ROOT}}/spec-package/README.md`).
3. **Plan gate:** before changing more than one file, a plan must exist in `.archcore/`
   (through Archcore MCP), approved by the user.
4. **Convergence gate:** before review — an explicit reconciliation of code and specification: each clause
   is implemented or deferred with a reason; there are no orphan relations; discrepancies are resolved as
   `code-wrong`/`spec-wrong`. The result — an entry in the evidence bundle.
5. **Review gate:** before merge/PR — post-code review by the host adapter's procedure
   (`{{REVIEW_SKILL}}`; with `none` — the built-in procedure described below):
   (1) code and quality (spec match, lint/format/typecheck, tests, edges, security, scope);
   (2) conformity to canonical documents — comparing the branch against `.archcore/`
   in both directions: `code-wrong` (the code violates the document) / `spec-wrong` (the document is outdated);
   (3) structural check (Graphify MCP/CLI, or an explicit grep fallback with a note in the report).
   The route and preliminary scoring of changes — read-only
   `python3 {{NEUTRAL_ROOT}}/tools/review-risk.py --repo . [--base <ref>] --strict`
   (without `--base` — coverage of the working tree, including untracked files).
   Optional: an external review engine (for example, `ocr` from Open Code Review) can supply
   machine-readable findings tied to lines (`--format json`), including in delegation
   mode, when the review is executed by the host agent itself and the engine only provides file selection and
   rules. The process, format, and verdict remain with the review-skill; findings are embedded into the
   evidence bundle as an `artefact`, and anything not covered by the engine — in `OPEN ITEMS`. The core works even without
   the engine: no external dependency and no configured LLM are required.
6. **Security/privacy/licensing gate:** check secrets, PII, and dependency licenses
   (`{{NEUTRAL_ROOT}}/spec-package/security-checklist.md`). A found secret or
   an unclosed PII issue — `BLOCK`.
7. **Approval gate:** `commit`/`push`/`merge`/`deploy` — only with the user's explicit permission.
8. **CI gate:** merge into the main branch — only through CI green + branch protection,
   without direct writing to the main branch. Mandatory read-only contour checks
   (provided in `{{NEUTRAL_ROOT}}/tools/`): `toolkit-drift.py --repo . --strict`
   (drift of managed content against `manifest.json`), `docs-lint.py --repo . --strict`
   (broken links and unrendered tokens), `debt-ratchet.py --repo . --strict`
   (ratchet of structural debt). Commented-out steps — in the CI template
   (`ci/sdlc-gates.yml.tmpl`, placed by `bootstrap.sh --with-ci`).
9. **Observation gate:** after rollout — close the observation loop into the spec
   (`{{NEUTRAL_ROOT}}/spec-package/observation-loop.md`): the signals declared in the spec
   are verified; drift is formalized as a new package, not a "silent" code edit.

**Evidence bundle** is mandatory at design/implement/review/security/release;
the format — `{{NEUTRAL_ROOT}}/spec-package/evidence-bundle.md`, storage — `.archcore/`
(`process/evidence`) through MCP.

Distinction: `egm-review` (design gate) — **pre-code**, spec review; the procedure
`{{REVIEW_SKILL}}` (review gate, with `none` — the built-in one) — **post-code**, review of the implementation
before merge.

## Report format (review)

`BLOCK: <must fix>` / `FIX: <should fix>` / `NIT: <optional>`.
BLOCK items are closed before merge; FIX — are closed or explicitly deferred with a reason.
