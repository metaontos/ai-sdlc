**English** | [Русский](README.ru.md)

# Canonical Specification Package (spec package)

In SDD, a specification is not one file but a **versioned package of interrelated normative
artifacts**. A package is a unit of control: it has one owner, one life cycle and one
set of evidence per gate.

The contents of this directory are copied into the target repository (`{{NEUTRAL_ROOT}}/spec-package/`).

## Package composition

| Artifact | Purpose | Type in Archcore | Directory |
|---|---|---|---|
| `SPEC.md` | normative requirements, scenarios, contracts, acceptance criteria | `spec` | `<locus>/specs/<id>/` or `.archcore/` |
| `PLAN.md` | decomposition into tasks with acceptance | `plan` | `.archcore/` (`process/plans`) |
| `DESIGN.md` / ADR | architectural decisions and their consequences | `adr` | `.archcore/` |
| `RESEARCH.md` | pre-code review (Goldfish) and research | `research` | `.archcore/` (`process/reviews`) |
| `EVIDENCE.md` | gate evidence package | `evidence` | `.archcore/` (`process/evidence`) |
| `TRACE` | typed connections with requirements/code/tests | relations | Archcore graph |

Specification template — [SPEC.tmpl.md](SPEC.tmpl.md). Connection types — [traceability.md](traceability.md).
Evidence — [evidence-bundle.md](evidence-bundle.md).

**Creation via Archcore MCP.** `create_document` requires `filename` (a mandatory
argument) in lowercase-kebab format (`^[a-z0-9]+(-[a-z0-9]+)*$`, e.g. `spec-001`);
the server rejects a name like `SPEC-1`. From the YAML header, `create_document`/`update_document`
save only `title` and `status` — so `id`/`lifecycle` are kept in the `# Meta` section
of the document body (see `SPEC.tmpl.md`), not in the header.

## Life cycle and statuses

The status of the package (and of each document in it) follows a single scale:

```text
draft → review → approved → implemented → verified → superseded
                     │            │            │
                     └────────────┴────────────┴──► rejected (from any state)
```

Transition rules:

| From | To | Entry condition | Mandatory evidence |
|---|---|---|---|
| `draft` | `review` | the package is assembled, `SPEC.md` and `TRACE` exist | — |
| `review` | `approved` | pre-code review (design gate) passed, `BLOCK`s closed | Goldfish report in `.archcore/` |
| `approved` | `implemented` | plan approved, code written, convergence passed | evidence bundle (tests/lint/CI) |
| `implemented` | `verified` | review gate and independent verification passed | evidence bundle + review report |
| `verified` | `superseded` | a new version of the package has been released or the requirement was canceled | `supersedes` link to the new package |

**Status encoding in the tool.** Archcore MCP (`create_document.status.enum`) operates on a
rough scale (`draft`/`accepted`/`rejected`). Up to `approved` the document is stored
as `draft`; starting from `approved` — as `accepted` (the `status:` field in the header, which
is saved by MCP). The exact life cycle step
(`review`/`implemented`/`verified`/`superseded`) is recorded by the `lifecycle:` field in the
`# Meta` section of the document body and in `TRACE`. This way the scale does not depend on the capabilities of a particular host.

## Nine life cycle stages

1. **Intake** — receiving a request, initial scope classification (triage).
2. **Discovery** — collecting facts, boundaries, constraints (recon, brownfield).
3. **Specification** — package assembly, `SPEC.md` + `TRACE`, status `draft → review`.
4. **Architecture & design** — ADR/`DESIGN.md`, linking decisions to requirements.
5. **Planning** — `PLAN.md`, verifiable tasks, status transition `review → approved`.
6. **Implementation** — code according to the approved plan.
7. **Convergence** — bringing code and specification together before review/merge, status transition
   `approved → implemented` (see below).
8. **Verification** — review gate + independent verifications, `implemented → verified`.
9. **Delivery & observation** — rollout, observation, feedback into the spec
   ([observation-loop.md](observation-loop.md)).

## Stage 7. Convergence (bringing code and spec together)

Convergence is a **mandatory explicit step between implementation and review/merge**. In it,
the divergence accumulated while writing the code is eliminated: code and specification are brought
into mutual correspondence **before** the change goes into the main branch.

Convergence checks:

- each clause of `SPEC.md` is either implemented or explicitly postponed with a reason;
- each significant code branch corresponds to a clause (no "code outside the spec");
- `TRACE` connections are restored: no orphan requirements and no orphan implementations;
- divergences are resolved by the rule: `code-wrong` (fix the code) or `spec-wrong`
  (fix the spec via MCP, with justification);
- the statuses of the package documents are raised to `implemented`.

The result of convergence is a record in the evidence bundle: a list of divergences and how each was closed.
A silent divergence between code and spec is not allowed.
