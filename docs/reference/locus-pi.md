**English** | [Русский](locus-pi.ru.md)

# Reference: `locus-forge/locus-pi` (originally requested as `locus-skills`)

External reference material (documentation level — D-k24). **Not part of the kit** and not a
dependency of it. The decision is D-k34.

**Name check:** the repository `locus-forge/locus-skills` **does not exist** — the GitHub API
returns `404` (`GET https://api.github.com/repos/locus-forge/locus-skills`); a search for
`locus-skills` returns unrelated projects. The `locus-forge` organization has a single public
repository — `locus-pi`; that is what was analyzed. There is a mirror `kroffske/locus-pi` that
points to LocusForge as the current source.

- Source: <https://github.com/locus-forge/locus-pi> (MIT, TypeScript; created 2026-09-22,
  last push 2026-11-23, 0 stars, 4 open issues).
- Package: `@locus-forge/locus-pi`; Pi discovers skills via `package.json#pi.skills`,
  external agents get managed symlinks.
- Composition: its own workflow DSL (`docs/workflows/dsl.md` and ~18 more documents — `running`,
  `evidence`, `budgets`, `inspection`, `replay`, `recovery-and-continuation`,
  `error-diagnostics`, `trust`), `examples/workflows/` (including `post-code-review` with the
  workflows `boundaries` and `contracts`), `AGENTS.md`, `.locus-topology.toml`, CI, git hooks.

## The four skills in `skills/`

| Skill | What it owns |
|---|---|
| `locus-pi-workflow-create` | Ordinary Pi workflow authoring: creation/repair via a compact lesson and cross-checking against the exact source; handoff to a run after a design review and source check |
| `locus-pi-workflow-create-detailed` | Step-by-step authoring and repair with exact-source checks; the detail changes the explanation, not the graph, the autonomy of children, routing, or authorization |
| `locus-pi-workflow-run` | Running, observing, and recovering an existing workflow, including a stopped run known only by `run id`; verifying the saved evidence |
| `external-locus-pi` | Bridge for external agents: the `external-locus-pi` CLI + `references/` for the inspected session |

## Why it is not integrated

**A different class of system.** The kit has process artifacts and conventions (spec, evidence,
gates, roles), while `locus-pi` has an executable workflow runtime. The overlap is only
categorical (“spec”, “evidence”, “budgets”, “recovery”); by layers they are different.

- All the skills are tightly bound to a foreign runtime: the native workflow tool in Pi, an npm
  package, the `external-locus-pi` CLI, a JS/TS DSL, `.locus-topology.toml`. Their knowledge is
  how to write and run Locus Pi workflows, not how to run an SDLC.
- Porting would mean the kit core depending on Pi — a violation of the host-agnostic invariant
  (currently only `python3` stdlib).
- It is not a duplication, so there is nothing to “replace” in the kit.

## What is worth taking as techniques (not skills)

1. **Symlinks instead of copying.** Source — a package, consumer — a link: the skill text does not
   drift. In the kit, `bootstrap.sh` copies templates into the target repository — a deliberate
   choice (the harness is self-sufficient without the kit); the contrast is worth keeping in mind.
2. **Fresh context for child agents** (“give each child the original Task and evidence;
   parent conversation is absent”) — in the kit this is already implemented at the process level:
   Goldfish/`egm-review` (D-k9) and parallel subagents.
3. **Constrained JSON instead of free text** (`schema` for child results,
   `--format json`) — the same course as in D-k33 (`artefact` in the evidence bundle).
4. **Budgets / replay / recovery / inspection** — the only topic where the project's experience is
   potentially valuable: the kit has a session ledger and an observation loop, but no budgets and
   no run replay. This is the design of a new layer, not skill integration.
5. **Trust model — as a warning, not a model to follow.** Their workflows are JavaScript — trusted
   code with full Node.js access, not in a sandbox, and `--approve` trusts the entire project. The
   kit is built the opposite way (read-only tools, approval gates); this must not be adopted.

## See also

- `DECISIONS.md` — D-k34 (decision), D-k32 (`agent-skills`), D-k33 (`open-code-review`).
- `docs/reference/agent-skills.md`, `docs/reference/open-code-review.md`.
