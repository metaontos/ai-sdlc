**English** | [Русский](README.ru.md)

# Module 04 - gate, security and observability

This module is about the “brakes” of the AI-SDLC process: points where the agent must stop,
security-harness, formal role contracts, context compilation, observation loop and metrics. There
is almost no code here - almost everything is about the discipline of proof.

## Learning Objectives

After the module you:

- name all nine gate points, their conditions for passage and mandatory proof;
- distinguish between `egm-review` (pre-code) and review-skill of the host agent (post-code) and
  the report format `BLOCK`/`FIX`/`NIT`;
- apply security/privacy/licensing gate to your diff and record the result in the `security:`
  section of the evidence bundle;
- read role contracts and collect context for the scope of the task;
- close the observation loop: recognize three types of drift and format it as a package;
- take SDD metrics with a read-only tool.

## Prerequisites

- Completed previous modules, most notably [Module 03 - Specification package and
  traceability](../03-spec-trace/README.md): harness applied to the repository, `.archcore/`
  exists, specification package is being maintained.
- The life cycle of SDD is clear: `intake → discovery → spec → design → plan → implementation →
  convergence → verification → delivery`.
- Sandbox `$SANDBOX` = `/tmp/ai-sdlc-sandbox` - a git repository with an already applied harness
  (`.trae/`).
- Kit = `<PATH_TO_AI_SDLC>`.
- In `PATH`: `archcore`, `python3`, `git`.

## Lesson 1. Nine gate

**gate** is the point where the agent is obliged to stop and not continue without fulfilling the
condition. Source - [sdlc-gates.md](../../../template/rules/sdlc-gates.md) and §4
[METHODOLOGY.md](../../../METHODOLOGY.md).

| # | Gate | When | Pass condition | Mandatory proof |
| --- | --- | --- | --- | --- |
| 1 | design gate | until specification approval (`standard`/`complex`) | Goldfish review (`egm-review`) completed, report in `.archcore/`, `BLOCK` closed | review report + evidence bundle |
| 2 | spec approval gate | specification approval | package status `review → approved` | `lifecycle:` in section `# Meta` + evidence bundle |
| 3 | plan gate | after building the plan (change >1 file) | plan in `.archcore/` approved by user | plan + evidence bundle |
| 4 | convergence gate | before review | each clause is implemented or deferred with a reason; no orphaned trace links; `code-wrong`/`spec-wrong` discrepancies are resolved | entry in the evidence bundle |
| 5 | review gate | after implementation, before merge/PR | review (review-skill of host agent) passed, findings closed | review report + evidence bundle |
| 6 | security/privacy/licensing gate | before merge | secrets/PII/licenses verified | `security:`-section evidence bundle |
| 7 | approval gate | before `commit`/`push`/`merge`/PR/deploy | explicit user permission | resolution (explicit response) |
| 8 | CI gate | on PR | mandatory checks are green, branch protection is active | link to CI run |
| 9 | observation gate | after rollout | signals declared in spec are verified; drift is decorated | entry to evidence bundle / new package |

Review differentiation: `egm-review` - **pre-code** (design gate, by spec, group of personas);
review-skill of the host agent - **post code** (review gate, by diff before merge).

Review report format:

```text
BLOCK: <must fix>     do not merge
FIX:   <should fix>   fix before merging or explicitly defer with a reason
NIT:   <optional>     minor issue
```

**Evidence bundle** is required at design/implement/review/security/release; format -
[evidence-bundle.md](../../../template/spec-package/evidence-bundle.md), storage - `.archcore/`
(`process/evidence`) via MCP. Evidence is accepted only if it is reproducible and obtained **not by
the same action** that is being verified (“verifier’s verification”). Lack of required proof = gate
failed.

## Lesson 2. Security/privacy/licensing gate

gate before merge; for `trivial`/`small` - shortened mode (secrets only). Source -
[security-checklist.md](../../../template/spec-package/security-checklist.md).

**Secrets.** Never read `.env` or files with secrets; do not pass them to prompts/logs. The MCP
config and code only contain references to environment variables, not values. The secret found in
the diff is `BLOCK`. Check example (check with stack):

```bash
git diff --cached | rg -i 'api[_-]?key|secret|token|password' || true
```

**PII.** Categories of personal data, basis for processing and storage period are declared in spec;
PII is not written to logs, metrics, or error messages; external calls (LLM/3rd parties) do not
receive PII without explicit resolution. Unclosed PII issue - `BLOCK`.

**Licenses and supply chain.** New dependencies are checked for license compatibility and origin;
versions are fixed (lock file), versions do not “float”; SBOM/vulnerability scan passed, if
applicable.

**Authority boundaries.** Write tools (production, database, deploy, payments, rights) - only with
explicit permission. The agent does not expand its own powers (it does not edit rules/CI bypassing
the gate). Irreversible operations have confirmation and a rollback plan.

**Result gate** — entry in the evidence bundle, section `security:`
(`secrets`/`licenses`/`privacy`).

## Lesson 3: Role Contracts and Context Compilation

**Role Contract** is a formal description of a role/subagent. Form (see
[contracts/README.md](../../../template/contracts/README.md)):

```text
role:        <role name>
input:       required inputs and their format
output:      expected outputs and their format
reads:       read access
writes:      where the role may write and which tool it may use
may:         permitted actions
must-not:    prohibited actions
failure:     what to do when prerequisites cannot be met
```

Roles: `orchestrator` (Elephant), `designer`, `implementer`, `reviewer`, `egm-persona` (read-only
subagent).

Powers are distributed across planes:

| Plane | Who | Can write |
| --- | --- | --- |
| Knowledge | Archcore MCP (sole writer - orchestrator) | `.archcore/` via MCP |
| Orchestration | Orchestrator | statuses, gate, routing |
| Execution | Implementer | code, tests, worktrees |
| Verification | Reviewer/subagent personas | reports; personas - only return findings |
| Delivery | person + CI | merge, deploy, branch protection |

**Invariant:** the writer in the Knowledge plane (aka Orchestrator) **is not** the sole author of
the review; verification roles are read-only and receive a null context.

**Context compilation** - explicit assembly of the role’s working context by scope
([compilation.md](../../../template/context/compilation.md)):

| scope | Knowledge | Execution | Verification |
| --- | --- | --- | --- |
| `trivial` | — | mutable file | playbook lint/build |
| `small` | closest file context | file + tests | playbook test |
| `standard` | SPEC + relevant ADR + locus | affected modules + playbooks | playbook test/lint/typecheck |
| `complex` | whole package spec + traceability graph + code map | affected modules + worktrees | playbooks + independent review |
| `debug` | spec/contract + logs/reproduction | reproduction + diagnosis | test regression |
| `onboard` | existing documentation (locus), README | entry points | — |

The context is captured in one line in the report:

```text
context: scope=<x>, sources=[.archcore/SPEC-12, ADR-3, docs/spec/...], graph=on|off
```

**Antipatterns:** “I will read the entire repository”; loading `.archcore/` without a specific
package; mixing locus documentation and duplicates from `.archcore/` in one context.

## Lesson 4. Observation loop and metrics

The life cycle does not end with merge: the observation is closed back to spec
([observation-loop.md](../../../template/spec-package/observation-loop.md)).

```text
spec (verified) → release → observe → feedback → drift? → spec update → re-verify
```

Three types of drift:

- **spec-drift** - code/behavior has departed from the specification;
- **observation-drift** - reality does not confirm the assumptions/outcomes spec;
- **temporal-drift** - the specification is out of date in time (dependencies, environment).

The drift is formalized by a **new package** (or by editing the current one via MCP
`update_document` with justification), and not by a “silent” code edit. The packet goes through the
normal cycle; the old packet is marked `superseded` with the association `supersedes`. Unverified
observations - `OPEN ITEMS` in evidence bundle; `OPEN ITEMS` for no reason - `BLOCK`.

**SDD metrics** ([sdd-metrics.md](../../../template/metrics/sdd-metrics.md)) are indicators of the
specification status, and **not** people KPIs:

| Metrica | Formula | Source | Landmark |
| --- | --- | --- | --- |
| Trace completeness | requirements with ≥1 `implements` and ≥1 `verifies` ÷ total requirements | graph Archcore/`TRACE` | ≥ 0.9 |
| Orphan count | orphan requirements + orphan implementations + orphan documents | file audit + code review | 0 (or explained) |
| Gate pass rate | gate passed the first time ÷ total gate | gate (evidence) reports | growth |
| Spec churn | document changes after `approved` ÷ total package changes | `git log` by doc-paths | moderate |
| Rework rate | packets returned `implemented → draft/review` ÷ total packets | status log | low |
| Lead time | `approved` to `verified` | timestamps of documents/gate | stable |

The tool counts documents by status, TRACE connections, trace completeness, orphan
requirements/documents and the number of documentation commits (`documentation_commits`). The
latter is not a Spec churn: it requires the packet history after `approved`. Orphan implementations
are checked by code review; `gate pass rate`/`rework rate`/`lead time` require a gate log and are
compiled manually. The fall of trace completeness or the growth of orphan is a signal to the
convergence stage.

## Key artifacts and links

| Artifact | Path to kit | Purpose |
| --- | --- | --- |
| Gate rules | [template/rules/sdlc-gates.md](../../../template/rules/sdlc-gates.md) | nine gate scenarios, review report format |
| Security checklist | [template/spec-package/security-checklist.md](../../../template/spec-package/security-checklist.md) | secrets, PII, licenses, authority boundaries |
| Observation loop | [template/spec-package/observation-loop.md](../../../template/spec-package/observation-loop.md) | delivery → observe → drift |
| Evidence bundle | [template/spec-package/evidence-bundle.md](../../../template/spec-package/evidence-bundle.md) | single artifact of evidence on the gate |
| Role contracts | [template/contracts/README.md](../../../template/contracts/README.md) | role shapes and planes |
| Compiling the context | [template/context/compilation.md](../../../template/context/compilation.md) | assembly of context by scope |
| SDD Metrics | [template/metrics/sdd-metrics.md](../../../template/metrics/sdd-metrics.md) | definitions and guidelines |
| Audit Tool | [template/tools/sdd_audit.py](../../../template/tools/sdd_audit.py) | read-only traceability and metrics |
| Manual / core | [METHODOLOGY.md](../../../METHODOLOGY.md), [README.md](../../../README.md) | §4, §14–§19 |
| Next module | [../05-contribute/README.md](../05-contribute/README.md) | development kit |

## Common mistakes

- Merge without going through the convergence gate: “the code and spec will disperse silently.”
- Assume that “everything is working” = gate passed, without the obligatory evidence bundle.
- Recognize evidence obtained by the same action that is being verified (the author verifies
  himself).
- Resolve code and spec disputes silently instead of `code-wrong`/`spec-wrong` with justification.
- Formalize the drift with a “quiet” code edit instead of a new package and connection
  `supersedes`.
- Treat metrics as KPIs of people, and not as indicators of spec status.
- Collect context “just in case” (the entire repository instead of a package under scope).
