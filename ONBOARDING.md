**English** | [Русский](ONBOARDING.ru.md)

# ONBOARDING — agent runbook

Step-by-step adoption of AI-SDLC into a target repository. This is the **main** document: if the
user gave a link to the `ai-sdlc` kit + a prompt — follow this runbook.

`<kit>` — the absolute path to the kit (`<PATH_TO_AI_SDLC>`, e.g. a clone of `ai-sdlc`).
`<repo>` — the absolute path to the target git repository.

Step order: **preflight → recon → params → dry-run → apply → archcore init → verify**.

## Step 0. Preflight (fail-first)

Check the environment before any changes. If even one condition is not met — stop
and report what is missing:

```bash
archcore --version                       # needed when HOST_MCP_MODE != none (for pi/generic — no)
python3 --version                        # mandatory
git -C <repo> rev-parse --is-inside-work-tree   # <repo> must be a git repository
test -f <kit>/bootstrap.sh               # the kit is in place
```

Do not "guess" and do not substitute default values in place of missing mandatory
dependencies — report the error immediately.
Bootstrap also checks the mandatory set of source resources (`required_groups`
in `bootstrap.sh`) before planning: an incomplete copy of the kit results in a refusal rather than a successful
installation without package/skill/tools. Restore the missing files from an agreed
version of the kit; do not bypass the check by deleting mandatory list items.

## Step 1. Recon (read-only)

Gather facts about the repository without changing anything:

- **Stack(s):** presence of `package.json`, `pyproject.toml`/`setup.py`/`requirements.txt`,
  `*.xcodeproj`/`Package.swift`, `build.gradle*`/`settings.gradle*`, `Podfile`.
  A polyglot monorepo is normal: there may be several stacks at once.
- **DOC_ROOT:** the first existing one from the host adapter's candidate list
  (`HOST_DOC_ROOT_CANDIDATES`, by default `docs/spec` → `docs`).
  If none exists — the parameter will remain empty (neutral wording in the rules).
- **Existing host harness:** `.trae/*` directories (for TRAE), `.ai-sdlc/*`, `.codex/*`,
  `.claude/*`, `.gemini/*` and the MCP config of the selected host. During recon we change nothing.
  On apply, the managed rules, MCP config, and `<SKILLS_DIR>/egm-review/SKILL.md`
  are updated from the kit; other user skills/specs/documents are not touched.
- **Symlinks:** managed files, their parents, and the backup must not be symlinks;
  if present, bootstrap refuses before writing.
- **Hardlink:** managed files with `st_nlink > 1` also cause a refusal before writing.
- **File types:** file destinations must be regular files; FIFOs and other
  special types cause a refusal before opening, including in dry-run.
- **Root instruction file (`<AGENTS_FILE>`):** either there are no markers, or there is exactly
  one `ai-sdlc-toolkit:start/end` pair in the correct order. Otherwise bootstrap
  refuses, the file must be fixed separately; damaged blocks are not
  silently restored.
- **CI:** whether `.github/workflows/` exists.
- **Archcore:** whether `.archcore/` already exists.

Useful commands (read-only):

```bash
ls -A <repo>
ls -A <repo>/<NEUTRAL_ROOT> 2>/dev/null
ls -A <repo>/<RULES_DIR> 2>/dev/null
ls -A <repo>/.github/workflows 2>/dev/null
grep -l "ai-sdlc-toolkit:start" <repo>/<AGENTS_FILE> 2>/dev/null
```

`<NEUTRAL_ROOT>`, `<RULES_DIR>`, `<AGENTS_FILE>`, and `<SKILLS_DIR>` — the layout of the selected
host (see `template/hosts/README.md`); for `trae` these are `.trae/ai-sdlc`, `.trae/rules`,
`AGENTS.md`, `.trae/skills`.

## Step 2. Params (confirmation with the user)

Show the user the recon result and suggest parameter values:

```text
PROJECT_NAME  = basename of the repo          (or a name from the user; flag --project-name)
REPO_PATH     = <repo>
DOC_ROOT      = docs/spec | docs | <empty>   (host adapter candidates)
ARCHCORE_BIN  = <output of command -v archcore>
BASELINE_TARGET = "Widely available" | "Newly available" | …   (target Baseline MWG for web tasks; flag --baseline-target, token `{{BASELINE_TARGET}}`; default "Widely available")
HOST          = trae | codex | opencode | pi | claude | gemini | generic   (layout adapter; default trae)
PROFILE       = <empty> | algoinsight | …   (set of rules/defaults for a family)
CI            = whether --with-ci is needed (no by default)
BACKUP        = yes | no   (--no-backup disables backup of state A in .sdlc-backup-A/; by default a backup is created)
```

**Wait for confirmation.** If the user is unsure about `DOC_ROOT` — clarify which
directory is the canonical documentation of the project.

> **Re-synchronizing an adopted repo: specify `--doc-root` explicitly.**
> Auto-detect goes through the host adapter's candidate list (`HOST_DOC_ROOT_CANDIDATES`,
> by default `docs/spec → docs`). If the project has a directory from this list that does not
> match the original one (e.g. a host spec directory), auto-detect will pick it and
> rewrite the locus in `<RULES_DIR>/sdlc-core.md`, `spec-package/SPEC.tmpl.md`, and
> the managed block of `<AGENTS_FILE>` — this is false drift, not a harness update. Take the value
> for the re-run from the project: `locus:` in `spec-package/SPEC.tmpl.md` or
> the path from `sdlc-core.md`. Example: `--doc-root docs`.

`--host NAME` selects the layout adapter from `template/hosts/<NAME>/` (canonical
content, rules/skill directories, MCP mode). `trae` is the reference; the other hosts have
status `verify` — their layout is checked against the host documentation before adoption
(see `template/hosts/README.md`). An unknown host is fail-first, before any file writes.

`--profile NAME` overlays `template/profiles/<NAME>/rules/*.md` on top of the base
rules as additional context (a matching file is appended to, the core is preserved)
and substitutes default values from `profile.conf` (`DOC_ROOT_DEFAULT`,
`RUN_GRAPHIFY_INSTALL`). For the TheALGOinsight family (bricks/prediction/engine)
use `--profile algoinsight`. An unknown profile is fail-first, before any file writes.

`--mode full|lite` selects the composition of the harness. Without the flag, the mode is taken from the
manifest, and on first installation — `full`. `lite` (experimental) suits a small project with a single
owner; switch to `full` when a team, several modules, or a risk to
data, money, and permissions appear. For `lite`:

- do not pass `--profile`, `--with-ci`, or `--baseline-target` — the installer will refuse;
- record the project specifics (check commands, constraints) in `<AGENTS_FILE>` outside
  the managed block;
- delete or rename your own `ai-sdlc-lite.md` if it differs from the template;
- check discrepancies with the command `make drift REPO=<repo>` from the kit directory: tools
  are not installed into the project.

Changing the mode: run `--mode <new> --dry-run`, check the `removed` lines, then repeat
without `--dry-run`. If the transition was interrupted, repeat the same command. The installer does not
switch a repository with several hosts. A kit version without mode support will install `full` on top of
`lite` — update the kit before running.

## Step 3. Dry-run

Show the plan without writing anything:

```bash
<kit>/bootstrap.sh --repo <repo> --doc-root <DOC_ROOT> [--baseline-target BL] [--host <NAME>] [--mode full|lite] [--profile <NAME>] [--project-name NAME] [--no-backup] --dry-run
```

Check that the printed file list matches expectations
(see `DECISIONS.md` → D-k4, D-k15). At this step the git status of the target repo **does not change**.

On a re-run against an already adopted repo: if the dry-run shows `updated` for
`rules/sdlc-core.md`, `spec-package/SPEC.tmpl.md`, or `AGENTS.md` — almost always this is a
`DOC_ROOT` mismatch (see the warning in Step 2), not a real update; reconcile
`--doc-root` with the project's original value before `apply`.

## Step 4. Apply

Apply the harness:

```bash
<kit>/bootstrap.sh --repo <repo> --doc-root <DOC_ROOT> [--baseline-target BL] [--host <NAME>] [--mode full|lite] [--profile <NAME>] [--project-name NAME] [--no-backup]
```

What will appear/change (details — D-k4, D-k15): rules in the host directory
(`<RULES_DIR>/sdlc-core.md`, `sdlc-gates.md`), the host MCP config (merge of the `archcore`
server), the managed block in `<AGENTS_FILE>`, canonical content in the host neutral
root — `playbooks/*.md`, `agents/egm-*.md` (4 Goldfish personas), `spec-package/*.md`,
`contracts/*.md`, `context/*.md`, `metrics/*.md`, eight read-only tools
`tools/*.py` (`sdd_audit.py`, `web-legacy-scan.py`, `toolkit-drift.py`, `debt-ratchet.py`,
`docs-lint.py`, `review-risk.py`, `skill-index.py`, `context-pack.py`); skill
`<SKILLS_DIR>/egm-review/SKILL.md`; the line `.sdlc-backup-*/` in `.gitignore`; the
`.sdlc-backup-A/` directory; in the neutral root also `hosts/README.md`, `hosts/hosts.conf`
and `manifest.json` (registry of managed artifacts — the basis for `toolkit-drift.py`).
With `--profile`, the profile context is added to the base rules. The original backup
is not overwritten (the `--no-backup` flag disables backup of state A); the existing
CI workflow under `--with-ci` is preserved.

If you need a workflow gate in CI — add `--with-ci`. Show `git status` and explain what changed.

## Step 5. Archcore init

Create the canonical document root:

```bash
cd <repo> && archcore init
```

This creates `.archcore/`. Verify that the directory has appeared and that the MCP server `archcore` in the
MCP config of the selected host (`<HOST_MCP_PATH>`) points to the absolute `--project <repo>`.

If an ADR about the documentation boundary is needed (Archcore ↔ existing documentation) — suggest
that the user create it via MCP (`create_document`, status `draft`).

## Step 6. Verify

Go through `<kit>/CHECKLIST.md` item by item in the "Installation" and "Behavior" sections:

- `make test` in `<kit>` — regression checks without starting MCP servers;
- `make verify` in `<kit>` — idempotency check on a temporary repo; the Archcore CLI is mandatory;
- re-run `bootstrap.sh` against `<repo>` — the tree must not change
  (`git status --porcelain` is empty, except for possible user edits);
- MCP: in the selected host session the `archcore` server responds (`list_documents`). Activation
  of the server is host-specific (A16):
  - `claude` — `.mcp.json` is declared as project-scope and requires approval: run
    `claude` in the repository and approve the `archcore` server (or enable
    `enableAllProjectMcpServers`); until then `claude mcp get archcore` shows
    `Status: Pending approval`, and `list_documents` will not respond;
  - `opencode` — when the CLI starts, a background service is brought up; stop it (`opencode
    service stop`) and restart the session so that the rules, skill, and MCP are reloaded;
  - `gemini`, `codex` — restart the host session so that `<RULES_DIR>`,
    `<SKILLS_DIR>`, and the MCP config are reloaded.

Check the Goldfish layer: canonical content (`agents/egm-*.md`, the `egm-review/` skill)
is in place in the neutral root/host skill directory. In a real host session, run the design
gate on a test spec — the swarm of read-only subagents forms findings, the report is written to
`.archcore/` via MCP [V]. If available — run the read-only audit
(`make audit REPO=<repo>`) to collect trace completeness and orphan details. Check
the process read-only tools of the harness: `make drift REPO=<repo>` (drift against
`manifest.json`), `make docs-lint REPO=<repo>`, `make debt REPO=<repo>`,
`make risk REPO=<repo>` — all must exit rc=0 on a fresh installation.

Report to the user: what was installed, what remains (Phase 2 — Graphify/Archify, CI),
what manual steps are required (restart the host session to reload `<RULES_DIR>`,
`<SKILLS_DIR>`, and MCP).

## Out of scope of the core

The harness does not install or configure external layers that need a server, network, or writes into
user configs (`~/`). An example is **Hindsight** (`hindsight.ai/oss`): the agent's long-term
memory (`retain`/`recall`/`reflect`) on top of Postgres+pgvector, installed with a separate
command `npx @vectorize-io/hindsight-coding-agents install <harness>`. If the user
asks — suggest the installation and its place in the workflow, but **do not embed** it into `bootstrap.sh`: this
would violate the core invariants (zero-dependency, read-only, host-agnostic, idempotency) and would set up
a second source of truth alongside `DECISIONS.md` and `.archcore` specs. A second example is
**UI UX Pro Max** (`uupm.cc`): an external design skill (UI styles, palettes, UX rules),
a companion to the web playbook; it is installed with its own CLI (`uipro init`), not `bootstrap.sh`. More —
in `hosts/README.md`, the "External optional layers" section.

## Prohibitions

- Do not perform `commit` / `push` / `merge` / PR / deploy without explicit user permission.
- Do not read `.env` and files with secrets.
- Do not touch user skills/specs/documents. Only the toolkit-managed skill
  `<SKILLS_DIR>/egm-review/SKILL.md` is updated from the kit together with the managed rules.
- Do not edit `.archcore/` directly — only via MCP.
