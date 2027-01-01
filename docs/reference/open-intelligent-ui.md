**English** | [Русский](open-intelligent-ui.ru.md)

# Reference: `wzc520pyfm/open-intelligent-ui`

External reference material (documentation level — D-k24). **Not part of the kit** and not a
dependency of it; this document records the assessment and preempts the recurring question
“should this be wired into the harness?”. The decision is D-k48.

- Source: <https://github.com/wzc520pyfm/open-intelligent-ui> (MIT, TypeScript; created
  2026-11-22, last push 2026-12-31, ~2.4k stars, 35 forks, 0 open issues, actively developed).
  “Intelligent Generative UI without a component catalog — the model builds pages on UI SDK and
  DESIGN.md.”
- Composition: the IUI markup language (Markdown plus tags for layout, for UI SDK behaviors and
  for state), a parser, an expression interpreter, a state store, five renderers
  (`@open-intelligent-ui/{react,vue,svelte,solid,web}`), a DESIGN.md token pipeline
  (`parseDesign` / `designToCss`) and a system-prompt builder (`buildSystemPrompt`), plus a
  checker and repair loop (`checkMarkup` / `repairMessage`).
- Delivery: `npm create open-intelligent-ui@latest <dir>` (templates `default` and `workbench`),
  or by hand `npm install @open-intelligent-ui/react @open-intelligent-ui/core @ui-sdk/react
  @ui-sdk/core`. Node 22+, pnpm, Vite and Vitest in the repository itself.
- Agent surface: `AGENTS.md` and `llms.txt` at the repository root, and three skills in
  `skills/` — `integrate` (wire a product), `intelligent-ui` (author IUI markup), `motion`
  (what should move, and reviewing it frame by frame).

## A different class of system

The project is a **product runtime**: it makes a chat model answer with an operable interface,
and the host embeds the renderer in its own application. The `ai-sdlc` kit is the **installer and
governance harness**: template rendering with tokens, the managed block of `AGENTS.md`, host
adapters (`template/hosts/`), canonical documents in Archcore, the specification package, nine
gates, the evidence bundle, read-only tools, regression tests.

The overlap is categorical only (“specification”, “docs”, “review”); by layers and mechanics they
are different. There is no duplicate of a kit layer, so there is nothing to “replace”.

## Map “their capability → our layer”

| `open-intelligent-ui` | Closest equivalent | Status |
|---|---|---|
| `integrate` skill (renderer, system prompt, streaming, tools, `onAction`) | — (application wiring, not process) | outside the kit |
| `intelligent-ui` skill (author and fix IUI markup) | stack knowledge, not SDLC process | outside the kit |
| `motion` skill (what change gets which motion, frame-by-frame review) | `template/playbooks/web.md` covers Baseline and MWG only; UI craft is outside the kit (D-k14, D-k45) | adjacent, not core |
| UI SDK behaviors (55 entry points, 367 parts) | — | outside |
| `DESIGN.md` tokens → CSS variables, prose into the system prompt | `DESIGN.md` in the specification package means an **ADR** (`.archcore/`); D-k14 forbids a competing `DESIGN.md` | **name collision, not an overlap** |
| `buildSystemPrompt`, `checkMarkup`, `repairMessage` | — (prompt engineering, not process) | outside |
| `AGENTS.md` + `llms.txt` + `skills/` for the host agent | `template/hosts/` host contract and adapters | same goal, different mechanism |
| pnpm/Vite/Vitest, Node 22, `pnpm test\|typecheck\|design:lint` | `template/playbooks/node.md`, `web.md` — install/test/build commands only | different scope |
| The model's markup is not executable code (tag whitelist, sanitized CSS) | kit's read-only tools and approval gates | same direction, different subject (contrast the trust model in D-k34) |

## Why it is not integrated

1. **A different class of system** — the same argument as for `locus-pi` (D-k34): an executable
   runtime for a product feature versus process artifacts and conventions. Its skills teach how
   to write IUI markup and wire a renderer, not how to run an SDLC.
2. **Core invariants.** Embedding brings an npm/pnpm runtime and a scaffold
   (`npm create open-intelligent-ui`) where the kit is zero-dependency (`python3` stdlib only),
   and it writes a new application tree outside `<NEUTRAL_ROOT>`. As a **project** dependency the
   library is entirely legitimate; as a harness layer it is not.
3. **Vendoring the skills was rejected** on the D-k32 grounds: the kit core would depend on a
   foreign markup language and package set, the host layer would be duplicated, `template/` would
   grow (token contract, `required_groups`) and third-party content would need maintenance.
4. **A second source of truth for design**, plus a hard **name collision**: here `DESIGN.md` is a
   design-token file read by both the renderer and the model, while in the specification package
   `DESIGN.md` is an architecture decision record. Merging them would break document
   classification in `.archcore/`.
5. **Domain knowledge, not process.** The kit deliberately does not ship UI-craft skills (the
   three unique domain topics in D-k32; the orthogonality argument in D-k45).

## Boundaries and risks

- **The `DESIGN.md` collision is the one real hazard.** In a project that uses the runtime, the
  token file and the specification package's `DESIGN.md` must live at different paths; they are
  never merged, and the project should say so in its own ADR.
- **External dependency:** npm packages, Node 22, pnpm; the scaffold creates a separate
  application tree. The version is pinned project-side; nothing enters the kit templates.
- **A rendered interface is not a passed gate.** Nothing here substitutes for Gate 4
  (convergence), Gate 5 (review) or the evidence bundle. The library's safety posture
  (whitelisted tags, sanitized CSS, no arbitrary execution of model output) is closer to the kit's
  read-only stance than an HTML/JS contract, but it is a property of the library, not a harness
  control.

## If the capability is needed in a specific project

Wire it in pointwise, at the project level, outside the kit templates:

```bash
npm create open-intelligent-ui@latest my-app                # renderer, prompt, stream, check, repair
npm create open-intelligent-ui@latest my-workbench -- --template workbench   # read/write host tools
```

Copy `skills/*/SKILL.md` into the project's skill directory for the host agent. Keep the runtime's
`DESIGN.md` (tokens) apart from the specification package's `DESIGN.md` (ADR). Record the choice in
the project's `DECISIONS.md` or ADR. Vendoring the whole project into `template/` was rejected
(D-k48).

## What is worth taking as techniques (not skills)

1. **Skills generated from one canonical source.** `pnpm generate:skills` rebuilds
   `skills/**/references/` from the prompt guides, so the guide and the references cannot drift.
   The kit also keeps one canonical source, but its skills are maintained rather than generated —
   the same anti-drift concern that made `locus-pi` use symlinks instead of copies (D-k34,
   technique 1).
2. **A checker that reads a reply the way the renderer would, without drawing it.** `checkMarkup`
   reconstructs what the renderer will see, and a test fails while the checker and the renderer
   disagree about a single prop — the same discipline as the kit's structural tests.
3. **“Working code is not the finish line.”** An animation counts as done only after it has been
   watched and read as intended; the same runtime-evidence loop the kit applies to its gates.
4. **A machine index beside the human one.** `llms.txt` at the repository root next to the human
   documentation, with `AGENTS.md` separating them by audience — a cheap convention worth keeping
   in mind for the kit's own entrypoints.

## See also

- `DECISIONS.md` — D-k48 (decision), D-k24 (documentation levels), D-k32 (`agent-skills`),
  D-k34 (`locus-pi`), D-k14 (Impeccable), D-k45 (UI UX Pro Max).
- `docs/reference/agent-skills.md`, `docs/reference/locus-pi.md`,
  `docs/reference/open-code-review.md`.
