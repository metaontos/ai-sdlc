**English** | [Русский](observation-loop.ru.md)

# Delivery & observation loop

Stage 9 closes the SDD loop: rollout and observation feed facts back into the specification.
Without feedback, the specification degrades into a "document of intent" that diverges from the system.

## Flow

```text
spec (verified) → release → observe → feedback → drift? → spec update → re-verify
```

## 1. Delivery

- [ ] The rollback plan from `SPEC.md` is current and executable.
- [ ] Rollout — only with the user's explicit permission (approval gate).
- [ ] Recorded in the evidence bundle: version/tag, link to the CI run, rollback method.

## 2. Observation

Observable signals are tied to the specification's outcomes:

| Source | What we look at | Link to spec |
|---|---|---|
| Metrics | those declared in `Observability` | `R-00x` / `Q-00x` |
| Logs/errors | new errors, degradation | `R-00x` |
| User feedback | mismatch with expectation | outcomes |
| Incidents | regressions | `verifies` |

## 3. Drift detection (drift)

**Drift** — a discrepancy between what is described and what is observed. Three kinds:

- **spec-drift** — code/behavior has moved away from the specification;
- **observation-drift** — reality does not confirm the assumptions/outcomes;
- **temporal-drift** — the specification is stale in time (dependencies, environment).

Drift check (read-only, if applicable):

```bash
python3 {{NEUTRAL_ROOT}}/tools/sdd_audit.py --repo . --trace --metrics
```

## 4. Feedback → spec update

- Detected drift is captured as a **new package** (or an edit of the current one via the MCP
  `update_document`), not as a "silent" code edit.
- The package goes through the normal cycle: design → design gate → plan → … → verified.
- The old package is marked `superseded` with the `supersedes` relation.

## 5. Cadence

- After each rollout — a short observation check (the signals declared in the spec).
- Periodically (per the project's decision) — a drift audit across all `verified` packages.

The result of observation is not a "note in chat" but an artifact: a record in the evidence bundle or
a new package. Unverified observations — `OPEN ITEMS` in the evidence bundle.
