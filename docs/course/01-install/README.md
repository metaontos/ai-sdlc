**English** | [Русский](README.ru.md)

# Module 01: Install the harness

Install the `ai-sdlc` harness in a target Git repository and verify the result. This
module follows [ONBOARDING.md](../../../ONBOARDING.md) and
[bootstrap.sh](../../../bootstrap.sh).

## Learning objectives

- Use the `bootstrap.sh` flags and explain why its preflight fails before writing.
- Explain idempotency and what the state A backup preserves.
- Navigate the host layer (`template/hosts/`): the contract, `host.conf`, the registry, and tokens.
- Complete the full sequence: `--dry-run`, apply, `archcore init`, and verify.
- Explain what bootstrap **does not do** and what [CHECKLIST.md](../../../CHECKLIST.md) checks.

## Prerequisites

- Complete [Module 00](../00-orientation/README.md).
- Have the `archcore` CLI on `PATH` (verified with v0.15.9), plus `python3` and `git`.
- Use a working Git repository as the target directory.
- Optional: `shellcheck` for `make lint` and `graphify` for Phase 2.

## Lesson 1: bootstrap.sh

`bootstrap.sh` installs the harness idempotently. It exits with an error if you omit
the required `--repo PATH`, which takes the absolute path to the target Git repository.

**Flags** (from the script header):

| Flag | Purpose |
|---|---|
| `--repo PATH` | Target Git repository (**required**) |
| `--host NAME` | Adapter from `template/hosts/` (default: `trae`) |
| `--project-name NAME` | Project name (defaults to the repository basename) |
| `--doc-root PATH` | Canonical documentation root (relative path; auto-detected by default) |
| `--baseline-target BL` | Modern Web Guidance Baseline target (`{{BASELINE_TARGET}}`, e.g. `Newly available`) |
| `--profile NAME` | Profile from `template/profiles/<NAME>` (one path component, e.g. `algoinsight`) |
| `--with-ci` | Also install a workflow under `.github/workflows/` |
| `--dry-run` | Print the plan without writing files |
| `--no-backup` | Do not save state A in `.sdlc-backup-A/` |

**Fail-first preflight.** Before writing anything, bootstrap requires the `template/`
directory, the `agents-sdlc-block.md`, `rules/sdlc-core.md`, and `rules/sdlc-gates.md`
templates, `python3`, `archcore` on `PATH`, and an existing Git repository. It also rejects
unknown hosts and profiles before writing to the target repository.

**Auto-detecting `DOC_ROOT`.** Bootstrap uses the first existing path listed by the host
adapter (`HOST_DOC_ROOT_CANDIDATES`; by default it checks `docs/spec` before `docs`).
If none exists, it uses the profile's `DOC_ROOT_DEFAULT` when set. Otherwise it leaves
the value empty and renders the rules with neutral wording.

**Idempotency.** Each write reports `created`, `updated`, or `unchanged`. Rerunning
bootstrap on an unchanged repository leaves the tree untouched (`git status --porcelain`
produces no output).

**State A backup.** On the first apply, bootstrap saves the existing managed files from
the plan in `.sdlc-backup-A/`. Files that did not exist before installation are absent
from the backup. Later runs do not overwrite state A. Bootstrap adds `.sdlc-backup-*/`
to `.gitignore`; `--no-backup` skips the backup. Managed paths, their parents, and the
backup cannot be symlinks: bootstrap rejects them before writing.

**What bootstrap does not do** (see [README.md](../../../README.md)):

- Create `.archcore/`; that is a separate `archcore init` step.
- Commit, push, merge, open a PR, or deploy.
- Install CI without `--with-ci` or change branch protection automatically.
- Modify user skills, specs, or other documents. The kit updates its toolkit-managed
  `<SKILLS_DIR>/egm-review/SKILL.md`.
- Read or write secrets. The MCP configuration contains only environment variable
  references and absolute paths.

## Lesson 2: Agent-agnostic host adapters

The process core is independent of the host. The `template/hosts/<NAME>/` adapter defines
the layout (see [template/hosts/README.md](../../../template/hosts/README.md)).

**Host contract:** six capabilities, with requirements shown below.

| # | Capability | Requirement |
|---|---|---|
| 1 | Persistent instructions | Required |
| 2 | Reusable procedures | Required |
| 3 | Tools and MCP | Required |
| 4 | Isolated subagents | Required for the design gate |
| 5 | Hooks and automation | Optional |
| 6 | External CI/CD | Required |

**`host.conf`** (`KEY=VALUE` lines):

```text
HOST_NAME            Host name (same as the directory name)
HOST_STATUS          reference | verify
HOST_NEUTRAL_ROOT    Destination for canonical content
HOST_RULES_DIR       Directory for rule files
HOST_SKILLS_DIR      Directory for reusable procedures and skills
HOST_AGENTS_FILE     File containing the managed rule block (AGENTS.md | CLAUDE.md | …)
HOST_RULE_FRONTMATTER  trae | claude | none (rule YAML frontmatter format)
HOST_DOC_ROOT_CANDIDATES  Candidate paths for DOC_ROOT auto-detection
HOST_MCP_PATH        MCP configuration path in the target repository
HOST_MCP_TEMPLATE    MCP configuration template (path relative to template/)
HOST_MCP_MODE        merge-json | write-file | merge-toml | none
HOST_MCP_JSON_KEY    Server container key: mcpServers | mcp
HOST_MCP_JSON_UNION  List-valued keys to merge (optional)
HOST_SUBAGENTS       yes | no | verify
HOST_HOOKS           <phase/mechanism>
HOST_GRAPHIFY_PLATFORM  Platform for project-level Graphify installation
```

**Registry.** `template/hosts/hosts.conf` lists
`HOSTS="trae codex opencode pi claude gemini generic"`. Bootstrap copies the README
and a registry snapshot to `<NEUTRAL_ROOT>/hosts/`. `trae` is the reference adapter
(`reference`). The others have status `verify`: check their layouts against the
host documentation.

**Template tokens:** `{{PROJECT_NAME}}`, `{{REPO_PATH}}`,
`{{ARCHCORE_BIN}}`, `{{DOC_ROOT}}`, `{{BASELINE_TARGET}}`, `{{HOST}}`, `{{HOST_STATUS}}`,
`{{NEUTRAL_ROOT}}`, `{{RULES_DIR}}`, and `{{SKILLS_DIR}}`. All hosts share the source rules
`sdlc-core.md` and `sdlc-gates.md`. The adapter determines where the rules are installed.

## Lesson 3: Archcore initialization, MCP, and verification

After installation, initialize the canonical documentation root separately:

```bash
cd "$SANDBOX" && archcore init      # creates .archcore/
```

**MCP.** `.trae/mcp.json` contains an `archcore` server with absolute paths for `command`
and `--project <repo>`. In `merge-json` mode, bootstrap extends `mcpServers` and preserves
existing keys. The MCP configuration contains no secrets.

**Verification.** Follow the Installation and Behavior sections of
[CHECKLIST.md](../../../CHECKLIST.md). Run the main automated checks:

```bash
make -C "$KIT" test          # regression tests without starting MCP servers
make -C "$KIT" verify        # idempotency check; requires the Archcore CLI on PATH
make -C "$KIT" lint          # shellcheck, if installed
make -C "$KIT" audit REPO="$SANDBOX"   # read-only traceability audit
```

**Restart the host session** to reload `.trae/rules`, `.trae/skills/`, and the MCP configuration.

## Key artifacts

| Artifact | Path | Purpose |
|---|---|---|
| Bootstrap | [bootstrap.sh](../../../bootstrap.sh) | Harness installation |
| Runbook | [ONBOARDING.md](../../../ONBOARDING.md) | Installation sequence |
| Checklist | [CHECKLIST.md](../../../CHECKLIST.md) | Installation acceptance |
| Host registry | [template/hosts/hosts.conf](../../../template/hosts/hosts.conf) | `HOSTS="trae codex opencode pi claude gemini generic"` |
| TRAE adapter | [template/hosts/trae/host.conf](../../../template/hosts/trae/host.conf) | Reference adapter |
| Host layer | [template/hosts/README.md](../../../template/hosts/README.md) | Contract and interface |
| Core rules | [template/rules/sdlc-core.md](../../../template/rules/sdlc-core.md) | `alwaysApply` |
| Previous module | [Module 00](../00-orientation/README.md) | Recon and the AI-SDLC model |

## Common mistakes

- **Omitting `--repo`.** The script exits immediately without this required flag.
- **Expecting bootstrap to create `.archcore/`.** Run `archcore init` separately.
- **Forgetting to restart the host session.** The host will not load the new rules, skills,
  or MCP configuration until then.
- **Ignoring a failed preflight.** Install `archcore` or `python3` first if either is unavailable.
- **Assuming idempotency protects manual edits to managed files.** A rerun leaves an
  unchanged installation untouched, but kit templates replace edits to the managed block,
  rules, and skill. User content outside managed areas is preserved.
- **Editing user skills, specs, or documentation as part of installation.** Apply only
  the agreed managed files from the kit. Do not remove `.archcore/`.
