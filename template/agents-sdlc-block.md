<!-- ai-sdlc-toolkit:start -->
## AI-SDLC (managed block)

> The block is managed by the `ai-sdlc` kit (host: **{{HOST}}**). Edit the template in
> `ai-sdlc/template/agents-sdlc-block.md`, then run `bootstrap.sh`.
> Manual edits inside the block will be overwritten.

### Working language

- Explanations, plans, and reports — in Russian. Code identifiers, paths, commands,
  schema keys, API/event names, and commit messages — in English.
- Do not artificially translate established terms and contract literals.

### Source of truth

Before changing code, study in order:

1. `.archcore/` — canonical specifications, ADRs, rules, and plans for **new** changes.
   Read and write — only through Archcore MCP tools.
   Exceptions for raw read-only: a given spec of the Goldfish persona and the file-based
   `sdd_audit.py` in selected roots; any writes are still only through MCP.
2. `{{DOC_ROOT}}` — canonical project documentation (locus).
   Read and edit it as-is; **do not duplicate** requirements between `.archcore/` and it.
3. The root instructions file (`AGENTS.md`/`CLAUDE.md`/`GEMINI.md`) and local
   rules — the repository's engineering rules.
4. `README.md` — launch and verification commands.
5. Existing tests and public contracts.
6. `graphify-out/graph.json` — the structural map of the code (Graphify MCP or CLI), if built.

If documents contradict the code — do not resolve the contradiction yourself:
describe it and request the user's decision.

### MCP tools

- **Archcore** (canonical documents): `init_project`, `list_documents`, `get_document`,
  `search_documents`, `create_document`, `update_document`, `remove_document`,
  `add_relation`, `remove_relation`, `list_relations`, `install_host_config`.
  All changes to `.archcore/` — only through MCP, not through direct file-write.
  A new record is created as `draft`; status `accepted` — after user confirmation.
- **Graphify** (structural map; Phase 2): `query_graph`, `get_node`, `get_neighbors`,
  `get_community`, `god_nodes`, `graph_stats`, `shortest_path`.
  CLI equivalents: `graphify query`, `graphify path`, `graphify explain`.
- **Archify** (visualization; Phase 2): skill, launched via the Node.js CLI (`finalize`, `compare`).

### Mandatory planning

Before changing more than one file:

1. Formulate the goal and the Definition of Done.
2. Load the host adapter's triage procedure (`{{TRIAGE_SKILL}}`) and follow it;
   with `none` — use the steps below.
3. Declare in a single line: `scope=<x>, loading=<skills>`
   (add `topology=multi-module` if the change affects several modules).
4. Gather context for the scope **in a single call** to `python3 {{NEUTRAL_ROOT}}/tools/context-pack.py`
   and declare `context: scope=<x>, sources=[...], graph=on|off`
   (rules — `{{NEUTRAL_ROOT}}/context/compilation.md`).
5. For `standard`/`complex`: design → Goldfish spec review (skill `egm-review`) →
   spec approval → plan → plan approval → tdd/debug → **convergence** →
   review → ship. For `trivial`/`small`: straight to tdd.

### Specification package, traceability, evidence

- Work is formalized as a package: `{{NEUTRAL_ROOT}}/spec-package/` (composition, lifecycle,
  template `SPEC.tmpl.md`). Status: `draft → review → approved → implemented → verified → superseded`.
- Relations are typed (`satisfies`/`implements`/`verifies`/…): `{{NEUTRAL_ROOT}}/spec-package/traceability.md`.
- Completion is confirmed by the evidence bundle, not by an assertion: `{{NEUTRAL_ROOT}}/spec-package/evidence-bundle.md`.
- Orphan detection: `python3 {{NEUTRAL_ROOT}}/tools/sdd_audit.py --repo . --trace`
  (auto-roots include `doc_root` from `{{NEUTRAL_ROOT}}/manifest.json`; for a directory outside
  auto-detection — `--docs-root <path>`).

### Goldfish review (design gate)

- Before spec approval for `standard`/`complex`, run the skill `egm-review`:
  a swarm of read-only subagent personas (`{{NEUTRAL_ROOT}}/agents/egm-*.md`) with zero context.
- The subagents read only the given spec file (limited raw read-only);
  **only this agent writes** the report to `.archcore/` through Archcore MCP.
- `BLOCK` items are closed before moving to the plan; if the subagent tool is absent — stop.
- Distinction: `egm-review` — pre-code (spec); the host adapter's procedure `{{REVIEW_SKILL}}`
  (with `none` — the built-in one) — post-code (before merge), see `{{RULES_DIR}}/sdlc-gates.md`.

### Read-only contour tools

Provided in `{{NEUTRAL_ROOT}}/tools/` (python3 stdlib; read-only, except for the explicit
`debt-ratchet.py --write-budget`):

- `context-pack.py` — gathering context for the scope (planning step 4).
- `review-risk.py` — routing/scoring of changes before review (`--base <ref>`; without a base — the working tree).
- `sdd_audit.py` — traceability/metrics and orphan detection.
- `toolkit-drift.py` / `docs-lint.py` / `debt-ratchet.py` — drift, links/tokens, debt (CI gate).
- `skill-index.py` — skill index/recommendations (advisory).
- `web-legacy-scan.py` — advisory scan of legacy practices of the web stack.

### Document routing (SDLC boundaries)

- `design`/`plan` create the specification and plan through Archcore MCP (`create_document`)
  in `.archcore/`. **Do not** use `docs/staging/specs/` and `docs/staging/plans/`.
- `archive`/`ship` **do not delete** `.archcore/` documents; they bring them up to date through
  MCP (`update_document`, status `accepted`).

### Web profile (Baseline)

- Web tasks go through the playbook `{{NEUTRAL_ROOT}}/playbooks/web.md`.
- The project's target Baseline — `{{BASELINE_TARGET}}`; every guidance answer addresses exactly it.
- The canonical source of recommendations — Modern Web Guidance
  (`https://developer.chrome.com/docs/modern-web-guidance`); the kit does not duplicate the catalog.
- Advisory scan of legacy practices (read-only, **does not** block the build):
  `python3 {{NEUTRAL_ROOT}}/tools/web-legacy-scan.py --repo .`.

### Permissions, security, and secrets

- Never perform `commit`, `push`, `merge`, PR, or deploy without the user's explicit permission.
- Never read `.env` and other files with secrets; do not pass secrets into LLM prompts.
- MCP configuration and code contain no secrets — only environment variables.
- Before merge — security/privacy/licensing gate: `{{NEUTRAL_ROOT}}/spec-package/security-checklist.md`.
- A role does not exceed the powers of its contract: `{{NEUTRAL_ROOT}}/contracts/README.md`.

### Contour synchronization (`bootstrap.sh`)

- Run a repeat pass with an **explicit** `--doc-root` (this project's locus: {{DOC_ROOT}}).
  If here it is `<не задан>` — DOC_ROOT is not set; specify `--doc-root <path>` on a repeat
  pass. Auto-detection selects the first existing directory from the host adapter's list and may
  rewrite the locus in `{{RULES_DIR}}/sdlc-core.md`, `{{NEUTRAL_ROOT}}/spec-package/SPEC.tmpl.md`
  and this managed block — this is false drift, not a contour update.
- Before `apply`, verify the `--dry-run` output: `updated` for `sdlc-core.md`, `SPEC.tmpl.md`, or
  the managed block of the instructions file almost always means a `DOC_ROOT` mismatch,
  not a real update.
- bootstrap preserves an existing CI workflow in `.github/workflows/` (`preserved`) and does not
  overwrite it with the stub template; a discrepancy with `template/ci/*.tmpl` is not drift.

### Commands

- Read-only checks via playbooks (`{{NEUTRAL_ROOT}}/playbooks/`), `git status`, `git diff`,
  `git log` — without confirmation.
- Requires explicit confirmation: `git commit`, `git push`, `git merge`, `gh pr create`,
  `docker build/push/prune`, `git push --force`, `git reset --hard`, `git clean -fd`, `rm -rf`.
<!-- ai-sdlc-toolkit:end -->
