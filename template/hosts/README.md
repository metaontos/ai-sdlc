**English** | [Русский](README.ru.md)

# Agent hosts (agent host adapter)

The AI-SDLC harness is **agent-agnostic**: the methodology describes *what* is required of the
environment, and the host implements it with its own means. This directory is the adapter layer:
it maps one canonical harness onto the layout of a specific host.

`bootstrap.sh --host <NAME>` selects the adapter (`trae` by default). The canonical content
(rules, playbooks, personas, skill, spec-package, contracts, context, metrics, tools) is the
same; only **where** it is placed and **how** MCP is declared differ.

In the source kit, this is where the adapters and the registry live. Into the target repository,
bootstrap copies this README and a snapshot of `hosts.conf`; the source `host.conf` and MCP
templates are not copied there. Adding/changing an adapter is done only in the source kit, then
apply is re-run.

## Host contract

A host supports SDD if it can do six things (the degree of obligation is in parentheses):

| # | Capability | Role in SDD | Obligation |
|---|---|---|---|
| 1 | Persistent instructions | language, hierarchy of sources of truth, authority boundaries | required |
| 2 | Reusable procedures | specification, design, plan, implementation, review, release | required |
| 3 | Tools (MCP/tool) | access to canonical documents and code structure | required |
| 4 | Isolated subagents | independent review with zero context (swarm) | needed for the design gate |
| 5 | Hooks/automation | enforcement of invariants outside the prompt | optional |
| 6 | External CI/CD | hard checks, branch protection, approvals | required |

## Adapter interface

An adapter is the directory `template/hosts/<NAME>/` with a `host.conf` file (`KEY=VALUE` lines):

```text
HOST_NAME            host name (= directory name)
HOST_GRAPHIFY_PLATFORM Graphify platform; required for RUN_GRAPHIFY_INSTALL=1
HOST_STATUS          reference | verify          — "reference" or "check against the host docs"
HOST_NEUTRAL_ROOT    where to place the canonical content (.trae/ai-sdlc | .ai-sdlc)
HOST_RULES_DIR       directory of rule files (.trae/rules | .ai-sdlc/rules)
HOST_SKILLS_DIR      directory of procedures/skills (.trae/skills | .agents/skills | …)
HOST_AGENTS_FILE     root instructions file (AGENTS.md | CLAUDE.md | GEMINI.md)
HOST_RULE_FRONTMATTER trae | claude | none        — YAML frontmatter format of rule files
HOST_DOC_ROOT_CANDIDATES auto-detect candidates for DOC_ROOT (e.g. "docs/spec docs")
HOST_MCP_PATH        path to the MCP config in the target repository
HOST_MCP_TEMPLATE    MCP config template (path relative to template/, usually hosts/<NAME>/…)
HOST_MCP_MODE        merge-json | write-file | merge-toml | none
HOST_MCP_JSON_KEY    (merge-json) server container key: mcpServers | mcp
HOST_MCP_JSON_UNION  (merge-json, optional) list keys to merge: instructions
HOST_TRIAGE_SKILL    name of the triage procedure (first step of the Mandatory workflow); none = built-in
HOST_REVIEW_SKILL    name of the post-code review procedure (Gate 5); none = built-in
HOST_SUBAGENTS       yes | no | verify
HOST_HOOKS           <phase/mechanism>
```

`HOST_TRIAGE_SKILL`/`HOST_REVIEW_SKILL` are **process attachment points**: the name of the
procedure the agent loads at the corresponding step. The value is substituted into the rules via
the tokens `{{TRIAGE_SKILL}}`/`{{REVIEW_SKILL}}`; with `none`, the built-in rules procedure
applies (the Mandatory workflow in `sdlc-core.md` / the review gate in `sdlc-gates.md`). The core
contains no host-specific procedure names.

`HOST_RULE_FRONTMATTER` defines how the adapter layer normalizes the YAML frontmatter of rule
files: `trae` — leave as is (`alwaysApply`/`globs`); `claude` — `globs` → `paths`, remove
`alwaysApply`; `none` — remove the frontmatter (plain Markdown). The rule core stores a
TRAE-compatible frontmatter, and host-neutral hosts drop it.

`HOST_MCP_MODE=merge-toml` embeds the MCP fragment between managed comment markers
(`# ai-sdlc-toolkit:start` / `# ai-sdlc-toolkit:end`) in the host's project TOML config
(e.g. `.codex/config.toml`), preserving the user part of the file.

The rules are factored out into a **shared** source: they are identical for all hosts, and the
adapter layer defines the directory. That is why `sdlc-core.md`/`sdlc-gates.md` do not depend on
the host.

## Registry

The full list is in [hosts.conf](hosts.conf)
(`HOSTS="trae codex opencode pi claude gemini generic"`). An unknown host is **fail-first**
(before any write to the target repository).

## Host compatibility

The cells are a guide. For hosts with status `verify`, the specific paths/formats are
**checked against the host documentation** before adoption.

| Capability | TRAE (reference) | Codex | opencode | pi agent | Claude Code | Gemini CLI | generic |
|---|---|---|---|---|---|---|---|
| Persistent instructions | `.trae/rules/*.md` (`alwaysApply`/`globs`) | `AGENTS.md` + `.ai-sdlc/rules/*.md` | `AGENTS.md` + `instructions` | `AGENTS.md` | `CLAUDE.md` + `.claude/rules/*.md` (`paths`) | `GEMINI.md` + `.ai-sdlc/rules/*.md` | `AGENTS.md` + `.ai-sdlc/rules/*.md` |
| Procedures | `.trae/skills/<name>/SKILL.md` | `.agents/skills/` | `.opencode/skills/` | `.pi/skills/` | `.claude/skills/` | `.gemini/skills/` | `.agents/skills/` |
| Tools / MCP | `.trae/mcp.json` (`mcpServers`) | `.codex/config.toml` — fragment | `opencode.json` (`mcp`) | none (verify) | `.mcp.json` (`mcpServers`) | `.gemini/settings.json` (`mcpServers`) | none (verify) |
| Isolated subagents | subagent launch tool (Task) | verify | verify | verify | yes | verify | verify |
| Hooks | Phase 3 | verify | plugins (verify) | verify | verify | verify | verify |
| CI/CD | GitHub Actions | GitHub Actions | GitHub Actions | GitHub Actions | GitHub Actions | GitHub Actions | GitHub Actions |

## External optional layers

Some capabilities are covered by external tools that are installed **separately** and lie
**outside the core invariants** (zero-dependency, read-only, host-agnostic, idempotency). They are
not a source of truth for the harness and are not included in `bootstrap.sh`; of the core, only
Graphify is wired in by a profile (`RUN_GRAPHIFY_INSTALL=1` + `HOST_GRAPHIFY_PLATFORM`), and even
then with a footprint-guard against non-idempotency.

- **Graphify** — a structural map of the code (`graphify-out/graph.json`); installed by a profile
  and referenced in the rules.
- **Hindsight** (`hindsight.ai/oss`) — long-term agent memory (`retain`/`recall`/
  `reflect`) on top of Postgres+pgvector. Installed by its own command
  `npx @vectorize-io/hindsight-coding-agents install <harness>` and writes the agent's
  **user** configs (hooks + the `hindsight` MCP server + skill) rather than the repository's
  `<NEUTRAL_ROOT>`. That is why it is **not embedded** in the kit: it requires a server/network,
  writes to `~/`, and has its own autoUpdate — this contradicts the core invariants. Treat it as
  an optional index on top of git history that does **not replace** the canonical source of truth
  (`<NEUTRAL_ROOT>`, `DECISIONS.md`, `.archcore` specs).
- **UI UX Pro Max** (`uupm.cc`, MIT) — an AI "design intelligence" skill (UI styles, palettes,
  fonts, UX rules, a design-system generator). Installed separately
  (`npm i -g ui-ux-pro-max-cli` → `uipro init --ai <agent>`) and lays out its skill in
  `<SKILLS_DIR>`; the search part is python stdlib **with no network**, but the installer itself
  is npm, and `--global` writes to `~/`. It is **not embedded** in the kit (npm dependency, writes
  outside the neutral root, large payload). Its role is a companion to the web playbook: the
  visual system, while the playbook owns the web standards. It creates no obstacles for
  `toolkit-drift`/`debt-ratchet`/`docs-lint`: a foreign skill subdirectory outside the manifest,
  and the tools skip dot-directories and non-source files.

## How to add a host in the source kit

The paths in the steps below refer to a clone of `ai-sdlc`, not to an installed harness:

1. Copy `template/hosts/generic/` (the host-neutral skeleton) or `template/hosts/pi/`.
2. Fill in `host.conf` (the reference is `template/hosts/trae/host.conf`).
3. If MCP is declared by a file — place the template **inside the host directory** and point to it
   in `HOST_MCP_TEMPLATE` (a path relative to `template/`, e.g. `hosts/trae/mcp.json.tmpl`), set
   `HOST_MCP_MODE` (`merge-json` | `write-file` | `merge-toml` | `none`). A missing
   template when `HOST_MCP_MODE != none` is fail-first.
4. Add the name to `hosts.conf`.
5. Mark `HOST_STATUS=verify` until the layout is verified on a live host.
6. If the profile requests Graphify, specify a supported `HOST_GRAPHIFY_PLATFORM`
   and check that `--project` installs the configuration of the selected host specifically.
7. Regenerate the golden fixtures and check the diff:
   `AI_SDLC_UPDATE_FIXTURES=1 python3 -m unittest discover -s tests -p 'test_round15_*.py'`,
   then `git diff tests/fixtures/` — only the expected layouts should change.
   Without regeneration, `make test` fails: `test_fixture_contains_every_registry_host` requires
   the set of hosts in the fixture and the registry to match.
