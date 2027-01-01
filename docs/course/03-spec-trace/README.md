**English** | [Русский](README.ru.md)

# Module 03 - Specification Package and Traceability

The module describes how a change is not formalized as a single file, but as a **versionable
package** of interconnected artifacts with a single life cycle, and how to track connections
between requirements, solutions, code and tests (traceability).

Theory - [METHODOLOGY.md](../../../METHODOLOGY.md) (§14–§15, §19). Canon - directory
[template/spec-package](../../../template/spec-package/README.md).

## Learning Objectives

After the module you will be able to:

- list the composition of the canonical specification package and document types in Archcore;
- parse the `SPEC.md` structure according to the `SPEC.tmpl.md` template, write regulatory clauses;
- explain the package status scale and status coding in the tool;
- build typed connections `TRACE` and read the traceability matrix;
- find orphan requirements/implementations/documents and evaluate blast radius;
- run a read-only audit of `sdd_audit.py` and interpret the report.

## Prerequisites

- Completed Module 02 (cycle and gate training manual).
- There is a sandbox `$SANDBOX=/tmp/ai-sdlc-sandbox` with applied harness and `.archcore/`.
- `python3` (stdlib) and Archcore MCP for document generation are available.

## Lesson 1. Canonical Specification Package

The specification in SDD is **not one file, but a versioned package** of interrelated normative
artifacts. A package is a **unit of control**: it has one owner, one life cycle and one set of
evidence per gate.

| Artifact | Purpose | Type in Archcore | Catalog |
| --- | --- | --- | --- |
| `SPEC.md` | regulatory requirements, scenarios, contracts, acceptance criteria | `spec` | `<locus>/specs/<id>/` or `.archcore/` |
| `PLAN.md` | decomposition into tasks with acceptance | `plan` | `.archcore/` (`process/plans`) |
| `DESIGN.md` / ADR | architectural decisions and their consequences | `adr` | `.archcore/` |
| `RESEARCH.md` | pre-code review (Goldfish) and research | `research` | `.archcore/` (`process/reviews`) |
| `EVIDENCE.md` | gate evidence package | `evidence` | `.archcore/` (`process/evidence`) |
| `TRACE` | typed connections with requirements/code/tests | relations | graph Archcore |

The structure `SPEC.md` is specified by the template
[SPEC.tmpl.md](../../../template/spec-package/SPEC.tmpl.md). Frontmatter (header): `title`,
`status`. Archcore MCP saves only these fields from the header, so `id`, `lifecycle`, `owner`,
`created`, `locus` are stored in the `# Meta` section of the document body. Key sections:

- **Problem** and **Intended outcomes** - problem and observed result (without solution);
- **Functional requirements** - clauses `R-001`, `R-002`, each **normative** (modal verb
  MUST/SHOULD/MAY), verifiable and has an ID;
- **Quality attributes** - `Q-001` (performance/reliability/security - measurable);
- **Acceptance criteria** — `AC-001 ← R-001` (how we check);
- **Trace links** - typed links (format -
  [traceability.md](../../../template/spec-package/traceability.md)).

Document types in Archcore: `spec`, `plan`, `adr`, `research`; connections are stored as
`relations`.

## Lesson 2. Life cycle and statuses

The status of the package and each document follows a single scale:

```text
draft → review → approved → implemented → verified → superseded
                     │            │            │
                     └────────────┴────────────┴──► rejected (from any state)
```

Transitions and required proofs (from
[spec-package/README.md](../../../template/spec-package/README.md)):

| From | B | Entry condition | Mandatory proof |
| --- | --- | --- | --- |
| `draft` | `review` | the package is assembled, there are `SPEC.md` and `TRACE` | — |
| `review` | `approved` | design gate passed, `BLOCK` closed | Goldfish report in `.archcore/` |
| `approved` | `implemented` | plan approved, code written, convergence completed | evidence bundle (tests/lint/CI) |
| `implemented` | `verified` | review gate and independent verification passed | evidence bundle + review report |
| `verified` | `superseded` | a new version has been released or the requirement has been canceled | link `supersedes` to the new package |

**Status coding in the tool.** Archcore operates with a rough scale
(`draft`/`accepted`/`rejected`): up to `approved` the document is stored as `draft`, starting from
`approved` - as `accepted`. The exact step (`review`/`implemented`/`verified`/`superseded`) is
recorded by the `lifecycle:` field in the `# Meta` section of the document body and in `TRACE`. So
the scale does not depend on the capabilities of a particular host.

Nine life cycle stages (numbered from spec-package):

1. **Intake** — receiving a request, triage.
2. **Discovery** - collection of facts, boundaries, limitations.
3. **Specification** — package assembly, `SPEC.md` + `TRACE`, `draft → review`.
4. **Architecture & design** - ADR/`DESIGN.md`, link to requirements.
5. **Planning** — `PLAN.md`, `review → approved`.
6. **Implementation** - code according to the approved plan.
7. **Convergence** - convergence of code and specification before review/merge, `approved →
   implemented`.
8. **Verification** — review gate + independent verifications, `implemented → verified`.
9. **Delivery & observation** - rollout, observation, feedback in spec.

## Lesson 3. Traceability

Traceability - **typed graph**: each edge has a type (semantics) and direction. Dictionary of
connection types:

| Type | Direction | Meaning |
| --- | --- | --- |
| `satisfies` | requirement → intent source | requirement satisfies purpose/constraint |
| `refines` | artifact → artifact | clarifies/details |
| `implements` | code → requirement | implementation satisfies the requirement |
| `verifies` | test → requirement | verification confirms the requirement |
| `derives-from` | artifact → artifact | withdrawn from |
| `depends-on` | artifact → artifact | order/data dependency |
| `mitigates` | decision → risk | removes risk |
| `supersedes` | new → old | replaces version |

Rules: an edge is always **typed** (an untyped “link” is not considered a graph); direction is
fixed (`A <type> B` - from source to target); one node-type-node pair occurs once.

**Traceability matrix** - projection of the “requirement × artifact” graph (columns
`implements`/`verifies`/`refines`, plus status); the source of truth is the graph.

**Orphan** - node without mandatory connections:

- **orphan-requirement** - requirement without `implements` and/or without `verifies`;
- **orphan-implementation** - a significant code branch without `implements` (out-of-spec code);
- **orphan-document** - a document without incoming/outgoing connections.

**Blast radius (impact analysis):** before changing a requirement/contract, traverse the graph from
the node along the edges `implements`, `verifies`, `refines`, `derives-from` and collect the
affected artifacts - they all fall within the scope of the changes.

## Lesson 4. Audit

The traceability and metrics audit is performed by the read-only tool
[tools/sdd_audit.py](../../../template/tools/README.md) (stdlib `python3`, does not change
anything):

```bash
python3 template/tools/sdd_audit.py --repo <path> --trace          # orphan detection and trace links
python3 template/tools/sdd_audit.py --repo <path> --metrics        # status, lifecycle, and documentation commits
python3 template/tools/sdd_audit.py --repo <path> --trace --metrics --json
python3 template/tools/sdd_audit.py --repo <path> --docs-root .archcore --docs-root docs/spec
```

Default documentation roots: `.archcore`, `docs/spec`, `docs` (existing ones are taken). From the
root kit it is convenient to call:

```bash
make audit REPO=/abs/path/to/repo
```

The report is **advisory in nature**: it does not block merge by itself, but each orphan found
should be either **closed** or **explicitly explained in the evidence bundle**. A requirement is
considered covered if it is the **target** of the relationship `implements`/`verifies` (that is, on
the right: `module implements R-001`, `test verifies R-001`). Links must be separate lines in the
`Trace links` / `TRACE` section or the `TRACE.md` document; educational code blocks are not taken
into account. Requirement area - document: `SPEC-001/R-001`. For inter-document links with an
ambiguous short ID, specify the full ID. Without completeness requirements = `null`, not 100%.

## Key artifacts and links

| Artifact/theme | File in kit |
| --- | --- |
| Package composition, statuses, convergence | [template/spec-package/README.md](../../../template/spec-package/README.md) |
| Specification template | [template/spec-package/SPEC.tmpl.md](../../../template/spec-package/SPEC.tmpl.md) |
| Dictionary of connections, orphan, blast radius | [template/spec-package/traceability.md](../../../template/spec-package/traceability.md) |
| Evidence bundle | [template/spec-package/evidence-bundle.md](../../../template/spec-package/evidence-bundle.md) |
| Audit and metrics | [template/tools/README.md](../../../template/tools/README.md) |
| Package and traceability in methodology | [METHODOLOGY.md](../../../METHODOLOGY.md) §14–§15, §19 |
| Previous module | [../02-workflow/README.md](../02-workflow/README.md) |

## Common mistakes

- **Making changes in one file** instead of a package means the owner, lifecycle and evidence are
  lost.
- **Write clauses without modality** (MUST/SHOULD/MAY) - the clause is not normative and not
  verifiable.
- **Confuse `status` and `lifecycle`**: `status` is the rough scale of the instrument
  (`draft`/`accepted`/`rejected`), the exact step is stored in the `lifecycle:` field.
- **Use an untyped "reference"** instead of a type reference.
- **Ignore orphan**: the report is advisory, but the orphan needs to be closed or explained.
- **Change requirement without blast radius** - affected artifacts are outside the scope.
- **Edit `.archcore/*.md` directly** instead of MCP (`create_document`/`add_relation`).
