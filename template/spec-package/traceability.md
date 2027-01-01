**English** | [Русский](traceability.ru.md)

# Traceability: typed connections

Traceability in SDD is not a list of links but a **typed graph**: each edge has a type
(semantics) and a direction. This allows asking the questions "what breaks if I change X"
(blast radius) and "are there requirements without an implementation" (orphan detection).

## Dictionary of connection types

| Type | Direction | Meaning | Example |
|---|---|---|---|
| `satisfies` | requirement → intent source | requirement satisfies a goal/constraint | `R-001 satisfies OUTCOME-2` |
| `refines` | artifact → artifact | clarifies/details | `ADR-3 refines R-001` |
| `implements` | code → requirement | implementation satisfies the requirement | `module.x implements R-001` |
| `verifies` | test → requirement | verification confirms the requirement | `test_y verifies R-001` |
| `derives-from` | artifact → artifact | derived from | `PLAN derives-from SPEC-12` |
| `depends-on` | artifact → artifact | order/data dependency | `R-004 depends-on R-001` |
| `mitigates` | decision → risk | removes risk | `ADR-5 mitigates RISK-2` |
| `supersedes` | new → old | replaces a version | `SPEC-12 supersedes SPEC-7` |

Rules:

- An edge is always **typed**; an untyped "link" is not considered a graph.
- Direction is fixed: we write `A <type> B` — from source to target.
- One "node-type-node" pair occurs **once**.
- In the file-based `TRACE`, both names are allowed: the canonical (`depends-on`) and the Archcore
  (`depends_on`); the file auditor normalizes them to one type. The prefix `rel:`
  (`R-004 rel:derives-from R-001`) is allowed and equivalent to a record without the prefix.

## Mapping to `add_relation` (Archcore)

The Archcore tool `add_relation` (Archcore v0.15.9) accepts only
`related`, `implements`, `extends`, `depends_on`, `supports`, `contradicts`, `supersedes`.
When an edge is duplicated, the graph takes the nearest supported type; the source of truth for
the file auditor is the `TRACE` itself:

| Type in `TRACE` | `add_relation` |
|---|---|
| `satisfies` | `supports` |
| `refines` | `extends` |
| `implements` | `implements` |
| `verifies` | `supports` |
| `derives-from` | `related` |
| `depends-on` | `depends_on` |
| `mitigates` | `supports` |
| `supersedes` | `supersedes` |

## Format for the file auditor

Connections are written as separate lines `A <type> B` in the `# Trace links` / `# TRACE`
section or in the `TRACE.md` document (`type: trace` / `relations` is also supported).
Markdown list markers and backticks around IDs are allowed. Examples in code blocks,
tables, and arbitrary mentions of connections are not counted as TRACE.

Requirements are declared by `## R-001` headings or `- R-001: ...` lines
(also `Q`, `BR`, `AC`, `RISK`, `OUTCOME`). Mentioning an ID does not create a requirement.
Each ID belongs to a document: `SPEC-12/R-001`, where `SPEC-12` is the `id` field
(from the header or the `# Meta` section of the body — see `SPEC.tmpl.md`; the value from the header takes priority);
without an `id`, the document path relative to the repository serves as the scope.
Within a document, `R-001` refers to its local requirement. In another document,
use the full ID if the short ID occurs in more than one specification.
Enclose paths with spaces in backticks: `feature spec.md/R-001`.

Document scopes must be unique: a collision of `id:` (including with a scope
specified by the path of another document) stops the audit. Explicit `--docs-root` values must
exist and resolve inside the repository. Errors reading, frontmatter, or input
paths, including enumeration of subdirectories, yield code `2` without a partial report;
the set of documents is not silently reduced. Nested symlink directories are prohibited:
to read their contents, choose a real directory inside the repository as a separate
`--docs-root`. A symlink alias of the selected root itself is normalized and allowed.
Markdown inputs must be regular files: FIFO and special types produce an error
before opening, without an incomplete report. A fence line with text after the delimiter does not close
the example; the TRACE lines it contains are still not counted as connections.

The file auditor reads Markdown, not the MCP graph, and does not check the existence of
code/tests by symbolic ID. Orphan implementations and evidence of test execution
require a separate review. In the absence of requirements, completeness = `null`,
not a fictitious 100%.

## Traceability matrix

For each specification, a "requirement × artifact" matrix is maintained:

| Requirement | Implementation (`implements`) | Verification (`verifies`) | Decision (`refines`) | Status |
|---|---|---|---|---|
| R-001 | `src/a.py` | `tests/test_a.py::t1` | ADR-3 | covered |
| R-002 | — | — | — | **orphan** |

The matrix is a projection of the graph; the graph is the source of truth.

## Orphan detection

**Orphan** — a node without mandatory connections:

- **Orphan requirement** — a requirement without `implements` and/or without `verifies`
  (not implemented or not verified).
- **Orphan implementation** — a significant code branch without `implements` (code outside the spec).
- **Orphan document** — a document without incoming/outgoing connections.

Orphan detection is part of the convergence stage and the review gate. Automatic check (read-only):

```bash
python3 {{NEUTRAL_ROOT}}/tools/sdd_audit.py --repo . --trace
```

The report does not block merge by itself, but each orphan found must be either closed
or explicitly explained in the evidence bundle.

## Blast radius (impact analysis)

Before changing a requirement/contract: traverse the graph from the node along the edges `implements`, `verifies`,
`refines`, `derives-from` and collect the affected artifacts. All of them fall within the scope of the changes.
