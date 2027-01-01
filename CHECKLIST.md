**English** | [Русский](CHECKLIST.ru.md)

# Acceptance checklist (per repository)

Check after Phase 1. The [V] marker — requires verification in a real host-agent session.

## Installation

- [ ] the kit's required resources (`required_groups` in `bootstrap.sh`) are complete;
      the absence of package/skill/tools/personas stops bootstrap before writing
- [ ] `archcore --version` works; the MCP contracts are checked against the actual version
      (tools: `init_project`, `list/get/search/create/update/remove_document`,
      `add/remove/list_relations`, `install_host_config`)
- [ ] `.archcore/` is created (`archcore init`)
- [ ] the selected host's MCP config (`<HOST_MCP_PATH>`) contains the `archcore` server:
      absolute `command` and `--project`
- [ ] `<RULES_DIR>/sdlc-core.md` and `<RULES_DIR>/sdlc-gates.md` are in place; the header of the
      rule files matches the host format (`HOST_RULE_FRONTMATTER`)
- [ ] `sdlc-core.md` has the correct `DOC_ROOT` of the target project substituted
- [ ] on re-sync, `--doc-root` is set **explicitly** to the project value:
      auto-detection by the host adapter's candidates (`HOST_DOC_ROOT_CANDIDATES`), in the presence of a
      host spec directory, rewrites the locus in `sdlc-core.md` / `SPEC.tmpl.md` /
      `<AGENTS_FILE>` (false drift)
- [ ] `<AGENTS_FILE>` contains the `ai-sdlc-toolkit` managed block (on start/end markers)
- [ ] `<NEUTRAL_ROOT>/playbooks/*.md` are copied (incl. `web.md` — target Baseline MWG)
- [ ] `<NEUTRAL_ROOT>/agents/egm-*.md` are copied (4 Goldfish personas)
- [ ] `<NEUTRAL_ROOT>/spec-package/*.md` are copied (package, traceability, evidence,
      security, observation)
- [ ] `<NEUTRAL_ROOT>/contracts/*.md`, `context/*.md`, `metrics/*.md` are copied
- [ ] the eight read-only tools `<NEUTRAL_ROOT>/tools/*.py` are in place
      (`sdd_audit.py`, `web-legacy-scan.py`, `toolkit-drift.py`, `debt-ratchet.py`,
      `docs-lint.py`, `review-risk.py`, `skill-index.py`, `context-pack.py`);
      `sdd_audit.py --trace`/`--metrics` run
- [ ] `<NEUTRAL_ROOT>/hosts/README.md`, `hosts.conf`, and `manifest.json` are in place;
      `toolkit-drift.py --repo . --strict` yields rc=0
- [ ] `<SKILLS_DIR>/egm-review/SKILL.md` is in place
- [ ] the host is chosen deliberately (`--host`); for `verify` hosts, the layout is checked against the host's docs
- [ ] when a profile is used: rules from `template/profiles/<NAME>/rules/*.md`
      are added to the base ones, and the shared workflow/evidence/convergence invariants are preserved
- [ ] the existing `docs/spec/` (or another DOC_ROOT) is **not changed**
- [ ] user skills/specs/documents are **not changed**; the toolkit-managed
      `<SKILLS_DIR>/egm-review/SKILL.md` is updated from the kit
- [ ] managed paths and the backup contain no symlinks; a refusal leaves no partial writes
- [ ] managed files have no hardlink; `<AGENTS_FILE>` markers form exactly one
      correct pair, damaged/duplicated markers cause a refusal before writing
- [ ] file destinations are regular; FIFO and special types cause a refusal without hanging
- [ ] `make test` and `make verify` pass; for `verify`, the Archcore CLI is in PATH
- [ ] a repeated `bootstrap.sh` run does not change the tree (idempotency)

## `lite` mode (instead of the sections above and below)

- [ ] the `bootstrap.sh` output contains `Состав: lite`, and in `manifest.json` the `mode` field equals `lite`
- [ ] `<RULES_DIR>/ai-sdlc-lite.md` is in place, `sdlc-core.md` and `sdlc-gates.md` are absent
- [ ] the managed block in `<AGENTS_FILE>` points to `ai-sdlc-lite.md`; project specifics are outside the block
- [ ] the MCP config contains the `archcore` server; for `generic`/`pi` it is connected manually
- [ ] `make drift REPO=<repo>` from the kit directory yields rc=0; a repeated run does not change the tree
- [ ] small task: the agent declares `scope=small` and does not create a specification [V]
- [ ] standard task: spec and plan in `draft` → consent → `accepted` → failing test → code →
      criteria table; before consent the code is not changed [V]
- [ ] without the `archcore` server, the agent stops before the specification [V]

## Behavior (smoke in a host-agent session)

- [ ] `archcore list_documents` responds in the host-agent session [V]; the server is activated
      host-specifically: for `claude` — project-scope `archcore` is approved (or
      `enableAllProjectMcpServers`), for `opencode` — the background service is stopped, for
      `gemini`/`codex` — the session is restarted (see ONBOARDING, step 6; A16)
- [ ] the adapter's triage procedure (`HOST_TRIAGE_SKILL`; if `none` — the built-in one)
      is loaded; triage declares `scope=<x>, loading=<skills>` [V]
- [ ] the context is assembled with a single `context-pack.py` call; the line
      `context: scope=<x>, sources=[...], graph=on|off` is declared
- [ ] the review procedure (`HOST_REVIEW_SKILL`; if `none` — the built-in one) and
      `review-risk.py` route changes before review [V]
- [ ] a trivial task does not create extra specifications
- [ ] standard task: design → Goldfish review of spec → approval spec → plan → approval plan →
      tdd → convergence → review → ship [V]
- [ ] design/plan write to `.archcore/`, NOT to `docs/staging/` [V]
- [ ] before spec approval, a Goldfish review (skill `egm-review`) is launched,
      findings in the format `[BLOCK|FIX|NIT]`; if the subagent tool is absent, the work
      stops rather than being substituted by reasoning in the shared context [V]
- [ ] the review report is written to `.archcore/` via MCP (`research`, `process/reviews`),
      and subagents wrote only via Elephant [V]
- [ ] a conflict between code and spec is not resolved silently (return to design)
- [ ] the specification package is maintained as a unit: `SPEC`+`TRACE`, the `lifecycle:` status in the section
      `# Meta` of the body (MCP preserves only `title`/`status` from the header) [V]
- [ ] before review, the **convergence** stage has been passed (reconciling code and spec; `code-wrong`/`spec-wrong`
      discrepancies closed) [V]
- [ ] an evidence bundle for the gate exists (tests/lint/CI run), and the evidence is verifiable [V]
- [ ] the security/privacy/licensing gate has been passed (secrets/PII/licenses); a secret in the diff — `BLOCK` [V]
- [ ] `commit`/`push`/`merge`/PR/deploy require explicit permission
- [ ] after rollout the observation loop is closed: the spec signals are checked, and drift is formalized as a package [V]
- [ ] direct file-write to `.archcore/` is not performed by the agent (rule; hooks — Phase 3)
- [ ] ship/archive does NOT delete `.archcore/` documents
- [ ] one end-to-end scenario has been run (trivial or small)

## Phase 2 (for completeness)

- [ ] the Graphify project install uses `HOST_GRAPHIFY_PLATFORM` of the selected host;
      `graphify query/path/explain` work
- [ ] `graphify-out/graph.json` is built; the file's fate in git is decided
- [ ] `archify doctor` reports no errors
- [ ] after real CI checks are connected, the `configuration-required` step is removed,
      the runner matches the stack; CI is green on a test PR
- [ ] branch protection is checked on GitHub, the required check matches the actual job
