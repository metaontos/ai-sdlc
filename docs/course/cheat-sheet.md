**English** | [Русский](cheat-sheet.ru.md)

# AI-SDLC cheat sheet

One page: commands, tokens, fields, and tables. The source is the kit
`<PATH_TO_AI_SDLC>`; if there is a discrepancy, trust the kit.

Course variables:

```bash
export KIT=<PATH_TO_AI_SDLC>
export SANDBOX=/tmp/ai-sdlc-sandbox
```

## Commands

```bash
# Applying the harness (idempotent)
./bootstrap.sh --repo "$SANDBOX" --dry-run                 # preview, writes nothing
./bootstrap.sh --repo "$SANDBOX"                           # apply (host trae by default)
./bootstrap.sh --repo "$SANDBOX" --host codex              # another host adapter
./bootstrap.sh --repo "$SANDBOX" --profile algoinsight     # family profile
./bootstrap.sh --repo "$SANDBOX" --baseline-target "Newly available"  # target Baseline MWG
./bootstrap.sh --repo "$SANDBOX" --with-ci                 # additionally a workflow in .github/

# Canonical root (a separate step, bootstrap does not create it)
cd "$SANDBOX" && archcore init                             # creates .archcore/

# Kit checks
make -C "$KIT" test                                        # regression tests
make -C "$KIT" verify                                      # dry-run → apply → re-apply → tree
make -C "$KIT" lint                                        # shellcheck (skipped otherwise)
make -C "$KIT" audit REPO="$SANDBOX"                       # read-only traceability/metrics
# Process read-only harness checks (against the installed NEUTRAL_ROOT)
make -C "$KIT" drift REPO="$SANDBOX"                       # drift against manifest.json
make -C "$KIT" docs-lint REPO="$SANDBOX"                   # documentation links and tokens
make -C "$KIT" debt REPO="$SANDBOX"                        # structural debt ratchet
make -C "$KIT" risk REPO="$SANDBOX"                        # change risk route (Gate 5)
make -C "$KIT" skills REPO="$SANDBOX"                      # skill index (advisory)
make -C "$KIT" context REPO="$SANDBOX" SCOPE=standard ARGS="--execution src/x.py"
```

`bootstrap.sh` flags: `--repo PATH` (**required**), `--host NAME`, `--project-name NAME`,
`--doc-root PATH`, `--baseline-target BL`, `--profile NAME`, `--with-ci`, `--dry-run`, `--no-backup`.

Auto-detection of `DOC_ROOT`: the first existing one among the host adapter's candidates
(`HOST_DOC_ROOT_CANDIDATES`; by default `docs/spec` → `docs`), otherwise the profile's
`DOC_ROOT_DEFAULT`.

Traceability audit directly (`python3`, stdlib, read-only):

```bash
python3 "$KIT/template/tools/sdd_audit.py" --repo "$SANDBOX" --trace
python3 "$KIT/template/tools/sdd_audit.py" --repo "$SANDBOX" --metrics
python3 "$KIT/template/tools/sdd_audit.py" --repo "$SANDBOX" --trace --metrics --json
python3 "$KIT/template/tools/sdd_audit.py" --repo "$SANDBOX" --docs-root .archcore --docs-root docs/spec
```

## What bootstrap does not do

- does not create `.archcore/` — that is a separate `archcore init`;
- does not do `commit` / `push` / `merge` / PR / deploy;
- without `--with-ci` does not install CI; it never configures branch protection;
- does not touch user skills, specs, and documents; the exception is the
  toolkit-managed `egm-review/SKILL.md`, which is updated from the kit;
- does not read or write secrets (the MCP config — only env references and absolute paths).

Rules, the managed AGENTS block, and kit copies are updated: idempotency does not guarantee
preserving manual edits to them. Backup A is created once; an existing CI is preserved.
Symlinks in managed paths are forbidden. `make verify` requires the Archcore CLI in `PATH`.

## host.conf fields

```text
HOST_NAME            host name (= directory name)
HOST_STATUS          reference | verify
HOST_NEUTRAL_ROOT    where to put the canonical content
HOST_RULES_DIR       directory of rule files
HOST_SKILLS_DIR      directory of procedures/skills
HOST_AGENTS_FILE     file of the repository rules managed block (AGENTS.md | CLAUDE.md | …)
HOST_RULE_FRONTMATTER  trae | claude | none — format of the rules' YAML header
HOST_DOC_ROOT_CANDIDATES  candidates for DOC_ROOT auto-detection
HOST_MCP_PATH        path of the MCP config in the target repository
HOST_MCP_TEMPLATE    MCP config template (path relative to template/)
HOST_MCP_MODE        merge-json | write-file | merge-toml | none
HOST_MCP_JSON_KEY    (merge-json) container key: mcpServers | mcp
HOST_MCP_JSON_UNION  (merge-json, opt.) list keys to merge
HOST_TRIAGE_SKILL    name of the triage procedure (first step); none = built-in
HOST_REVIEW_SKILL    name of the post-code review (Gate 5); none = built-in
HOST_SUBAGENTS       yes | no | verify
HOST_HOOKS           <phase/mechanism>
HOST_GRAPHIFY_PLATFORM Graphify platform (required if the profile includes installation)
```

Registry: `template/hosts/hosts.conf` — `HOSTS="trae codex opencode pi claude gemini generic"`
(`trae` — reference, the rest — verify). The MCP template lives **inside the host directory**
(`template/hosts/<NAME>/`), while `HOST_MCP_TEMPLATE` specifies the path **relative to `template/`**.

## Render tokens

```text
{{PROJECT_NAME}} {{REPO_PATH}} {{ARCHCORE_BIN}} {{DOC_ROOT}} {{BASELINE_TARGET}}
{{HOST}} {{HOST_STATUS}} {{NEUTRAL_ROOT}} {{RULES_DIR}} {{SKILLS_DIR}}
{{TRIAGE_SKILL}} {{REVIEW_SKILL}}
```

Rules contain no host-specific paths — the layout is set by the adapter from `host.conf`.

## Agent report lines

```text
scope=<trivial|small|standard|complex|debug|vague|onboard>, loading=<skills>
context: scope=<x>, sources=[.archcore/SPEC-12, ADR-3, docs/spec/...], graph=on|off
```

If several `scope` values fit — the **smaller** one is chosen. `.env` and secrets never
end up in context.

## Nine gates

| # | Gate | When | Pass condition | Evidence |
|---|---|---|---|---|
| 1 | design | before spec approval | Goldfish review (`egm-review`), `BLOCK`s closed | report + evidence |
| 2 | spec approval | spec approval | `review → approved` | `lifecycle:` + evidence |
| 3 | plan | after the plan (change >1 file) | plan approved by the user | plan + evidence |
| 4 | convergence | before review | clauses closed/deferred, no orphans, divergences resolved | a record in evidence |
| 5 | review | after implementation | the host's review skill passed, findings closed | report + evidence |
| 6 | security/privacy/licensing | before merge | secrets/PII/licenses checked | `security:` in evidence |
| 7 | approval | before commit/push/merge/PR/deploy | explicit user permission | permission |
| 8 | CI | on a PR | mandatory checks green | CI run link |
| 9 | observation | after rollout | spec signals checked, drift recorded | evidence / a new package |

Review separation: `egm-review` — **pre-code** (design gate, swarm of read-only personas,
zero context); the host's review skill — **post-code** (review gate, by diff before merge).
Report format: `BLOCK` (must not merge) / `FIX` (before merge or defer with a reason) /
`NIT` (a minor thing).

## Specification package and statuses

Package composition: `SPEC.md` (spec), `PLAN.md` (plan), `DESIGN.md`/ADR, `RESEARCH.md`
(research), `EVIDENCE.md` (evidence, `process/evidence`), `TRACE` (relations).
The unit of management is the **package** (one owner, one lifecycle, one evidence).

```text
draft → review → approved → implemented → verified → superseded
                     │            │            │
                     └────────────┴────────────┴──► rejected
```

The Archcore tool knows a **coarse** scale (`draft`/`accepted`/`rejected`): before `approved` — `draft`,
from `approved` — `accepted`, rejection — `rejected`. The exact step is stored in the `lifecycle:` field and in `TRACE`.

## Relation types (TRACE)

| Type | Direction | Meaning |
|---|---|---|
| `satisfies` | requirement → intent source | satisfies a goal/constraint |
| `refines` | artifact → artifact | refines/details |
| `implements` | code → requirement | the implementation satisfies the requirement |
| `verifies` | test → requirement | the check confirms the requirement |
| `derives-from` | artifact → artifact | derived from |
| `depends-on` | artifact → artifact | an ordering/data dependency |
| `mitigates` | decision → risk | removes a risk |
| `supersedes` | new → old | replaces a version |

A requirement is covered if it stands as the **target** of an `implements`/`verifies` relation
(on the right: `module implements R-001`, `test verifies R-001`). An untyped “reference”
is not counted by the graph. An orphan is a node without mandatory relations; blast radius is a
graph traversal before changing a requirement.

The file auditor does not check the existence of code or the execution of tests. Without requirements,
completeness = `null`. ID collisions, read/frontmatter errors, and incorrect explicit roots
produce code `2` without a partial report. Its read-only access to `.archcore` is allowed;
writes there are performed only through MCP.

## SDD metrics (spec indicators, not people's KPIs)

| Metric | Formula | Guideline |
|---|---|---|
| Trace completeness | requirements with `implements` and `verifies` ÷ total | ≥ 0.9 |
| Orphan count | orphan requirements + implementations + documents | 0 (or explained) |
| Gate pass rate | gates passed first time ÷ total gates | growing |
| Spec churn | changes after `approved` ÷ total changes | moderate |
| Rework rate | returns `implemented → draft/review` ÷ packages | low |
| Lead time | from `approved` to `verified` | stable |

## Three kinds of drift

- **spec-drift** — code/behavior has moved away from the spec;
- **observation-drift** — reality does not confirm the spec's assumptions/outcomes;
- **temporal-drift** — the spec has aged (dependencies, environment).

Drift is recorded as a **new package** (or an edit via MCP `update_document`) with a
`supersedes` relation, not a “silent” code edit.

## Kit map

```text
bootstrap.sh          idempotent application of the harness
Makefile              help / bootstrap / dry-run / test / verify / audit / lint
template/
  rules/              sdlc-core.md (alwaysApply), sdlc-gates.md (gates)
  hosts/<NAME>/       host.conf + MCP config template; hosts.conf — the registry
  spec-package/       specification package, statuses, convergence, evidence
  contracts/          role contracts (input/output/permissions)
  context/            compilation.md — context compilation by scope
  metrics/            sdd-metrics.md
  playbooks/          test/lint/build/typecheck commands by stack (web.md — Baseline MWG)
  profiles/<NAME>/    profile: additional rule sections + profile.conf
  tools/sdd_audit.py  read-only traceability and metrics
  tools/web-legacy-scan.py  read-only scan of legacy web-stack practices
  tools/context-pack.py  context assembly for a scope (Mandatory workflow item 4)
  tools/review-risk.py  change route/scoring before review (Gate 5)
  tools/toolkit-drift.py  drift of managed content against manifest.json
  tools/docs-lint.py  lint of documentation links and tokens
  tools/debt-ratchet.py  structural debt ratchet
  tools/skill-index.py  skill index/recommendations (advisory)
```

Process edits — only in `template/`, then a rollout via `bootstrap.sh`; a core decision —
in `DECISIONS.md` (`D-kN`), a change in composition — in `CHANGELOG.md`.
