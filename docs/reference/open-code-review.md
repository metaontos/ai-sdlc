**English** | [Русский](open-code-review.ru.md)

# Reference: `alibaba/open-code-review`

External reference material (documentation level — D-k24). **Not part of the kit** and not a
dependency of it: the engine is wired in optionally, and the core works without it. The decision
is D-k33.

- Source: <https://github.com/alibaba/open-code-review> (Apache-2.0, “AI-powered code
  review CLI”; grew out of an internal Alibaba assistant — two years in production).
- Delivery: `npm install -g @alibaba-group/open-code-review` → the `ocr` command; a Go binary,
  requires Git ≥ 2.41.
- Modes: `ocr review` (workspace / `--from --to` / `--commit`), `ocr scan` (full files without a
  diff), `ocr delegate` (the host agent performs the review, the engine provides file selection and
  rules — no LLM key needed). Machine output: `--format json --output <file>`; it has sessions and `--resume`.
- Integrations: Claude Code / Codex / Cursor / Kimi / OpenCode plugins, a portable agent skill,
  an MCP server, CI (GitHub Actions, GitLab, GitFlic, Gerrit), OpenTelemetry, a session viewer.

## A layer, not a duplicate of the review step

The engine sits at the same process step (Gate 5, review before merge), but it covers the **mechanics**
of the check, not the procedure. Separation of roles:

- **Host agent's review skill** — the process, the criteria (spec match, docs, tests, edges, security,
  scope), and the verdict format `BLOCK / FIX / NIT`. Remains primary.
- `ocr` — the executing engine: deterministic file selection, bundling of related files into
  isolated subagents, review rules bound to paths, comment positioning and reflection modules.
  It delivers findings, not a verdict.

## Map “their capability → our layer”

| `ocr` capability | Closest equivalent in the kit | Status |
|---|---|---|
| Review before merge | Gate 5 → host agent's review skill | matches in purpose, not in mechanics |
| Report format | `BLOCK / FIX / NIT` (`rules/sdlc-gates.md`) | stays with the kit |
| Reviewer independence | evidence bundle “checking the checker”, `egm-review` (design) | stricter in the kit for the design phase |
| Cross-checking code against the spec | Gate 4 convergence (`code-wrong` / `spec-wrong`) | stays with the kit |
| Secrets and licenses | Gate 6 + `spec-package/security-checklist.md` | does not overlap |
| Deterministic file selection, diff coverage completeness | — | **new** |
| Comment positioning (line-level), reflection module | — | **new** |
| Machine-readable review artifact (`--format json`) | evidence bundle, the `artefact:` field | **new**: findings as evidence |
| Review rules bound to paths | `rules/` with `globs` — for the executing agent | **new** for the reviewer |
| Full-file scan without a diff (`ocr scan`) | `sdd_audit.py` / `web-legacy-scan.py` (documents, legacy practices) | **new** for code quality |
| Review and metrics in CI | Gate 8, CI template — a skeleton of checks | partial |
| Run reproducibility, review quality metrics | — | **new** |

## Boundaries and risks

- **Recall is understated by the project itself** (a deliberate choice in favor of precision): a
  “green” run without an explicit record of what is uncovered in `OPEN ITEMS` gives a false sense
  of a passed gate.
- **External dependency**: a Go binary, a configured LLM, and a provider in default mode. It is not
  part of the kit core; in `delegate` mode no key is needed — the host agent performs the review.
- **The engine's review rules** do not replace `rules/` and `security-checklist`: a double source of
  truth for criteria is unacceptable, and the criteria and severity stay with the kit.
- **Precision over completeness**: the AACR-Bench benchmark (50 repositories, 200 PRs, 1505
  reference defects) shows higher Precision and F1 at ~1/9 of the tokens versus general-purpose
  agents — that is, the engine improves noise suppression rather than replacing an independent pass.

## How to wire it in

1. Optionally, at the project level: `npm i -g @alibaba-group/open-code-review`, `ocr config`.
2. The preferred mode for the harness is delegation: `ocr delegate preview` /
   `ocr delegate rule <files>`; the host agent performs the review in our format.
3. Findings are imported into the evidence bundle (Gate 5) as `artefact`; anything uncovered goes
   into `OPEN ITEMS`.
4. The engine is not vendored into the kit templates; the version is pinned on the project side.

## See also

- `DECISIONS.md` — D-k33 (decision), D-k9 (Goldfish), D-k14 (Impeccable), D-k32 (`agent-skills`).
- `rules/sdlc-gates.md` — Gate 5 (review), Gate 4 (convergence), Gate 8 (CI).
- `spec-package/evidence-bundle.md` — the evidence format and the `artefact:` field.
