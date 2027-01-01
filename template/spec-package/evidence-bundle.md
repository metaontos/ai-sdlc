**English** | [Русский](evidence-bundle.ru.md)

# Evidence bundle — evidence for the gate

Stage completion in SDD is confirmed by **evidence**, not by the agent's assertion.
An evidence bundle is a single artifact per gate, assembled from verifiable sources.

Stored in `.archcore/` (`process/evidence`), type `evidence`, via the Archcore MCP.
Evidence **must be reproducible**: another person/agent repeats the result from it.

## What goes in

| Category | Minimum | Example |
|---|---|---|
| Tests | command + result | `uv run pytest -q → 128 passed` |
| Lint / types | command + result | `ruff check . → clean` |
| Build | command + result | `pnpm build → ok` |
| CI | link to run | `https://github.com/.../actions/runs/<id>` |
| Manual checks | steps + observable effect | screenshot, output, log |
| Traceability | result of `sdd_audit.py --trace` | orphans: 0 |
| Security | scan result | `gitleaks → no leaks` |

## Format

```text
EVIDENCE: <gate: design|plan|implement|review|security|release>
SPEC: SPEC-<NNN> (lifecycle=<state>)
DATE: <YYYY-MM-DD>

CHECKS
- <check-id>: <команда> → <результат> (artefact: <путь/ссылка>)

TRACE
- orphans: <n>; uncovered requirements: <n>

SECURITY
- secrets: <none|findings>; licenses: <ok|findings>; privacy: <notes>

OPEN ITEMS
- <что не проверено и почему>
```

## Accepting evidence

- Evidence is accepted if it **can be reproduced** and was obtained
  **not by the same action** being checked (checking the checker — see below).
- Missing mandatory evidence = gate **not passed**, even if "everything works".
- `OPEN ITEMS` without a reason = `BLOCK`.

## Checking the checker

The author of a change cannot unilaterally accept their own evidence as sufficient:

- design gate — isolated persona subagents (Goldfish), zero context;
- review gate — an independent review-skill pass against the branch, not against the intent;
- for `complex` — a separate persona/evaluator that did not take part in the implementation.
