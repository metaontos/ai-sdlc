**English** | [Русский](sdd-metrics.ru.md)

# SDD metrics

Metrics make the process observable: you can see where the specification loses connection with the code
and where the process is merely formal. The definitions below are a minimal set; the computed ones are via
`{{NEUTRAL_ROOT}}/tools/sdd_audit.py`.

The contents are copied into the target repository (`{{NEUTRAL_ROOT}}/metrics/`).

## Definitions

| Metric | Formula | Source | Target |
|---|---|---|---|
| **Trace completeness** | requirements with ≥1 `implements` relation **and** ≥1 `verifies` ÷ total requirements | Archcore graph / `TRACE` | ≥ 0.9 |
| **Orphan count** | number of orphan requirements + orphan implementations + orphan documents | file audit + code review | 0 (or explained) |
| **Gate pass rate** | gates passed on the first attempt ÷ total gates | gate reports (evidence) | growth |
| **Spec churn** | changes to package documents after `approved` ÷ total package changes | `git log` over doc paths | moderate |
| **Rework rate** | packages that returned `implemented → draft/review` ÷ total packages | status log | low |
| **Lead time** | from `approved` to `verified` | document/gate timestamps | stable |

## What the tool computes

```bash
python3 {{NEUTRAL_ROOT}}/tools/sdd_audit.py --repo . --trace --metrics
```

- documents by status/`lifecycle`;
- requirement declarations and typed relations in explicit TRACE sections of Markdown;
- trace completeness, orphan requirements, and orphan documents;
- **`documentation_commits`** — the number of commits of the selected documentation roots
  over the git history (if available). This is not Spec churn: the moment of `approved` and the share
  of subsequent changes are not computed here.

Orphan implementations are checked by a separate code review. Spec churn requires the package
history and the moment of `approved`; `gate pass rate`, `rework rate`, and `lead time` require a gate
log. These metrics are aggregated manually/by the project's script, not replaced by a commit
counter. If there are no requirements, trace completeness = `null` (not 100%).

## How to use

- Metrics are **not** people's KPIs; they are indicators of the specification's state.
- A drop in trace completeness or a rise in orphans is a signal to the convergence stage.
- Metrics are read together with the evidence bundle, not instead of it.
