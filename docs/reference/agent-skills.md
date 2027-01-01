**English** | [Русский](agent-skills.ru.md)

# Reference: `addyosmani/agent-skills`

External reference material (documentation level — D-k24). **Not part of the kit** and not a
dependency of it; this document records the assessment and preempts the recurring question
“should this pack be wired into the harness?”. The decision is D-k32.

- Source: <https://github.com/addyosmani/agent-skills> (MIT, “production-grade
  engineering skills for AI coding agents”).
- Composition: 25 Markdown skills (24 lifecycle + the meta-skill `using-agent-skills`) and nine
  slash commands — `/spec`, `/plan`, `/build`, `/test`, `/constraints`, `/review`, `/webperf`,
  `/code-simplify`, `/ship`.
- Delivery: `npx skills add addyosmani/agent-skills` (skills CLI, 70+ agents) or the native
  plugins/marketplaces of hosts; host instructions live in `docs/<host>-setup.md` inside the
  pack itself.

## A layer, not a duplicate of the kit

`agent-skills` is a **content pack of knowledge** (“how to do it well”): skills, steps, gates,
anti-rationalization tables. The `ai-sdlc` kit is the **installer and governance harness**:
template rendering with tokens, the managed block of `AGENTS.md`, host adapters (`template/hosts/`),
canonical documents in Archcore, the specification package, nine gates, the evidence bundle,
read-only tools, regression tests.

Overlap — by topics; divergence — by mechanics: nearly every topic in the pack is already covered
by harness layers or by the environment.

## Map “their skill → our layer”

| `agent-skills` | Closest equivalent | Status |
|---|---|---|
| `using-agent-skills` (meta-router) | host agent's triage skill + triage table in `rules/sdlc-core.md` | duplicate |
| `interview-me`, `idea-refine` | host agent's triage skill (scope `vague`), skill `brainstorming` | duplicate |
| `spec-driven-development` (PRD, `CONSTRAINTS.md`) | host agent's design skill + `spec-package/` + Archcore | duplicate; diverges on locus |
| `constraint-driven-development` | `rules/sdlc-core.md`, `CHECKLIST.md` | duplicate |
| `planning-and-task-breakdown` | host agent's plan skill + `spec-package/` | duplicate |
| `incremental-implementation`, `git-workflow-and-versioning` | host agent's tdd skill, atomic-commit-discipline | duplicate |
| `test-driven-development` | host agent's tdd skill (+ the environment skill of the same name) | duplicate |
| `doubt-driven-development` (fresh-context review) | Goldfish / `egm-review` (D-k9) | duplicate; stricter in the kit (swarm of personas) |
| `code-review-and-quality`, `code-simplification` | host agent's review skill, `TRAE-code-review`, coderabbit | duplicate (except `code-simplification`) |
| `debugging-and-error-recovery` | host agent's debug skill, `TRAE-debugger` | duplicate |
| `security-and-hardening` | `spec-package/security-checklist.md` (D-k23) | duplicate |
| `documentation-and-adrs` | Archcore `create_document`, `DECISIONS.md` | duplicate |
| `ci-cd-and-automation` | `template/ci/*`, CI gate No. 8 (`rules/sdlc-gates.md`) | duplicate |
| `context-engineering` | `template/context/compilation.md` | duplicate |
| `observability-and-instrumentation` | `spec-package/observation-loop.md` | partial: the drift loop exists, telemetry does not |
| `performance-optimization`, `browser-testing-with-devtools` | chrome-devtools plugin, MWG (D-k31) | outside the kit; covered by the environment |
| `frontend-ui-engineering`, `api-and-interface-design`, `deprecation-and-migration` | — (Impeccable — adjacent, D-k14) | **not covered** |
| host setup doc | `template/hosts/` | same goal, different mechanism |

## Unique topics

Three **domain** topics have no coverage: UI engineering (components, design systems, WCAG),
API/interface design (contract-first, Hyrum's Law), and code simplification and deprecation/migration.
These are domain skills, not process; the kit deliberately does not ship them.

## If a topic is needed in a specific project

Wire it in pointwise and outside the kit templates, at the project level:

```bash
npx skills add addyosmani/agent-skills --skill frontend-ui-engineering
```

Vendoring the entire pack into `template/` was rejected (D-k32): divergence on the specification
locus, two gate models, a second meta-router, duplication of the host layer, and maintenance of
third-party content.

## See also

- `DECISIONS.md` — D-k32 (decision), D-k24 (documentation levels), D-k9 (Goldfish), D-k14 (Impeccable).
