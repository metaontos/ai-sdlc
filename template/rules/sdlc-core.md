---
description: Core AI-SDLC rules for tasks in the {{PROJECT_NAME}} project
globs:
alwaysApply: true
---

# Project Rules (AI-SDLC)

## Source of truth hierarchy

1. `.archcore/` — canonical specifications, ADRs, rules, and plans for **new** changes.
   Read and write — only through Archcore MCP tools (`init_project`, `list_documents`,
   `get_document`, `search_documents`, `create_document`, `update_document`, `remove_document`,
   `add_relation`, `remove_relation`, `list_relations`, `install_host_config`).
   Limited exceptions for raw read-only: a given spec of the Goldfish persona
   and the file-based `sdd_audit.py` (Markdown in selected roots). They write nothing;
   any changes to `.archcore/` remain only through MCP.
2. `{{DOC_ROOT}}` — canonical project documentation (locus). Edit it as-is;
   **do not duplicate** requirements between `.archcore/` and it.
3. The root instructions file (`AGENTS.md`/`CLAUDE.md`/`GEMINI.md`) and local
   rules — the repository's engineering rules.
4. `README.md` — launch and verification commands.
5. Existing tests and public contracts.
6. `graphify-out/graph.json` (Graphify MCP or CLI) — the structural map of the code, if built.

If documents contradict the code — do not resolve the contradiction yourself:
describe it and request the user's decision.

## Canonical specification package

- New work is formalized as a **package** of interrelated artifacts, not a single file:
  `{{NEUTRAL_ROOT}}/spec-package/` (`README.md` — composition and lifecycle, `SPEC.tmpl.md`).
- Status follows the scale **draft → review → approved → implemented → verified → superseded**
  (rejection — `rejected`). The tool's coarse scale — `draft`/`accepted`/`rejected`
  (the `status:` field in the header); the exact step is recorded by the `lifecycle:` field in the `# Meta` section
  of the document body, since Archcore MCP preserves only `title`/`status` from the header.
- Nine stages, including the **convergence** stage (reconciling code and spec) — mandatory
  before review/merge.

## Traceability

- Relations between artifacts are **typed** (`satisfies`, `refines`, `implements`,
  `verifies`, `derives-from`, `depends-on`, `mitigates`, `supersedes`);
  the vocabulary and matrix — `{{NEUTRAL_ROOT}}/spec-package/traceability.md`.
- Before changing a requirement — impact analysis over the graph (blast radius).
- Orphan detection (read-only): `python3 {{NEUTRAL_ROOT}}/tools/sdd_audit.py --repo . --trace`.
  Auto-roots include `doc_root` from `{{NEUTRAL_ROOT}}/manifest.json`; for a directory outside
  auto-detection, add `--docs-root <path>` (multiple are allowed).

## Evidence-based completion

- Completion of a stage is confirmed by an **evidence bundle**, not by the agent's assertion:
  `{{NEUTRAL_ROOT}}/spec-package/evidence-bundle.md`.
- The author of a change does not deem their own evidence sufficient (verification of the verifier).

## Document routing

- `design`/`plan` write the specification and plan through Archcore MCP (`create_document`) into `.archcore/`.
  **Do not** use `docs/staging/specs/` and `docs/staging/plans/`.
- `archive`/`ship` **do not delete** `.archcore/`; they bring it up to date through `update_document`
  (status `accepted` — after user confirmation).
- Direct file-write into `.archcore/*.md` is prohibited.

## Mandatory workflow

- Before a task that changes code, load the host adapter's triage procedure (`{{TRIAGE_SKILL}}`)
  and follow it; if the value is `none`, use the built-in procedure — the steps of this section.
- Declare in a single line: `scope=<trivial|small|standard|complex|debug|vague|onboard>, loading=<skills>`
  (add `topology=multi-module` if the change affects several modules/repositories).
- Gather context for the scope **in a single call** to `python3 {{NEUTRAL_ROOT}}/tools/context-pack.py`
  and declare: `context: scope=<x>, sources=[...], graph=on|off`
  (rules — `{{NEUTRAL_ROOT}}/context/compilation.md`).
- For `standard`/`complex`: design → Goldfish spec review (skill `egm-review`) →
  spec approval → plan → plan approval → tdd/debug → **convergence** →
  review → ship. Do not change code before the plan is approved.
- Goldfish review — a mandatory design gate: a swarm of read-only subagent personas produces findings
  in `.archcore/`; `BLOCK` items are closed before spec approval. Full gate scenarios — in
  `sdlc-gates.md`.
- For `trivial`/`small`: straight to tdd.

## Approval gates

- Never perform `commit`, `push`, `merge`, PR, or deploy without the user's explicit permission.
- Any changes to `.archcore/` — only through MCP.
- For write-tools (production, DB, deployment, payments, permissions) — only with explicit permission.

## Role contracts

- Powers and prohibitions of roles (orchestrator, designer, implementer, reviewer, persona) —
  `{{NEUTRAL_ROOT}}/contracts/README.md`. A role does not exceed its powers.

## Secrets and security

- Never read `.env` and files with secrets; do not pass secrets into prompts.
- MCP configuration contains no secrets — only environment variables.
- Before merge — security/privacy/licensing gate:
  `{{NEUTRAL_ROOT}}/spec-package/security-checklist.md`.

## Stack checks

Test / lint / build / typecheck commands for a specific stack — in the playbooks:
`{{NEUTRAL_ROOT}}/playbooks/` (start with `README.md` there).

For web tasks the target Baseline and the guidance channel — in `{{NEUTRAL_ROOT}}/playbooks/web.md`:

- The project's target Baseline — `{{BASELINE_TARGET}}`; recommendations — from Modern Web Guidance
  (`https://developer.chrome.com/docs/modern-web-guidance`).
- Advisory scan of legacy practices (read-only, does not block the build):
  `python3 {{NEUTRAL_ROOT}}/tools/web-legacy-scan.py --repo .`.
