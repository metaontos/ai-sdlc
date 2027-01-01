**English** | [Русский](README.ru.md)

# ai-sdlc — a portable AI-SDLC adoption kit

[![CI](https://github.com/metaontos/ai-sdlc/actions/workflows/ci.yml/badge.svg)](https://github.com/metaontos/ai-sdlc/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A universal set of templates and scripts for adopting AI-SDLC
(**host-agent rules + Archcore MCP + specification package and gates**, optionally
Graphify / Archify) in **any** git repository — without binding to a specific project,
language, or stack.

The harness is **agent-agnostic**: the process core (specification package, traceability,
gates, evidence, metrics) does not depend on the host; the layout for a specific agent is set by the
`template/hosts/<NAME>/` layer (`--host`). TRAE is the reference adapter.

The kit is generalized from `algoinsight-sdlc` and **consolidates** it: the sole owner of process
templates is `ai-sdlc`; the specifics of the `algoinsight` family are expressed by the
`--profile algoinsight` profile, and `algoinsight-sdlc` is archived (2026-10-28).

## What this gives you

After applying the harness to the target repository, the agent (in any host):

- plans changes via `.archcore/` (Archcore MCP) rather than "in words";
- passes a pre-code Goldfish review of the specification by a swarm of read-only personas (design gate);
- manages the SDD lifecycle: `intake → discovery → spec → design → plan → implementation
  → convergence → verification → delivery`;
- reconciles code and spec before merge (convergence) and confirms the result with an evidence bundle;
- does not do `commit` / `push` / `merge` / PR / deploy without explicit permission;
- keeps the existing project documentation as the source of truth and **does not duplicate** it.

The full methodology is in [docs/methodology/sdd-methodology.md](docs/methodology/sdd-methodology.md)
(SDD theory + a map "concept → kit artifact"); a short operational version is in
[METHODOLOGY.md](METHODOLOGY.md).

A hands-on course (modules + labs + self-checks + capstone) for the "operator" and
"contributor" roles is in [docs/course/](docs/course/README.md); a one-page summary is
[docs/course/cheat-sheet.md](docs/course/cheat-sheet.md).

## Quick start

Three equivalent entry points.

### 1. Prompt in a new chat (recommended)

Open the target repository in your host agent (TRAE, Codex, opencode, …) and paste the prompt
from [PROMPT.md](PROMPT.md), substituting the absolute path to the repository. The agent will read
[ONBOARDING.md](ONBOARDING.md) and perform the adoption step by step.

### 2. bootstrap.sh

```bash
# preview (writes nothing)
./bootstrap.sh --repo /abs/path/to/repo --dry-run

# apply (default host trae)
./bootstrap.sh --repo /abs/path/to/repo

# another agent host (see template/hosts/)
./bootstrap.sh --repo /abs/path/to/repo --host codex

# with a profile (e.g. algoinsight family specifics)
./bootstrap.sh --repo /abs/path/to/repo --profile algoinsight

# target Baseline MWG for the web stack (default Widely available)
./bootstrap.sh --repo /abs/path/to/repo --baseline-target "Newly available"
```

The harness is **agent-agnostic**: `--host NAME` selects the layout adapter from
`template/hosts/<NAME>/` (`trae` is the reference; `codex`/`opencode`/`pi`/`claude`/`gemini`/`generic`
have status `verify`). For details, see [template/hosts/README.md](template/hosts/README.md).

#### `lite` mode (experimental)

For a small project with a single owner the full harness is overkill. `lite` mode installs
a single process rule, a short managed block, the Archcore MCP config, and a manifest:

```bash
./bootstrap.sh --repo /abs/path/to/repo --mode lite --dry-run
./bootstrap.sh --repo /abs/path/to/repo --mode lite
```

| | `full` (default) | `lite` |
|---|---|---|
| When to choose | A team, several modules, risk to data, money, or rights | A single owner, a small project |
| Specification and consent before code | Yes | Yes |
| Tests and no publishing without permission | Yes | Yes |
| Review by personas, evidence bundle, convergence | Yes | No |
| Plan after acceptance | Kept | Deleted, the specification remains |
| Profiles, `--with-ci`, `--baseline-target` | Yes | No |

Without `--mode`, a repeated run takes the mode from the manifest. The mode can be switched in either
direction: the installer will delete only unmodified files recorded in the manifest, and will refuse
on manual edits. Only one mode is allowed per repository for all hosts. For details, see
[ONBOARDING.md](ONBOARDING.md); the decision is `D-k47`.

### 3. TRAE skill

```bash
cp -R template/skill/ai-sdlc-bootstrap ~/.trae/skills/
```

A slash command `ai-sdlc-bootstrap` will appear in any project.

## Contents

```text
README.md            this file
LICENSE              MIT license
CONTRIBUTING.md      how to contribute and the rules for editing the core
CODE_OF_CONDUCT.md   code of conduct (Contributor Covenant 2.1)
SECURITY.md          security policy and private disclosure
METHODOLOGY.md       portable process handbook
ONBOARDING.md        agent runbook: recon → params → apply → archcore init → verify
PROMPT.md            ready-made prompt for a new chat
AUDIT-PROMPT.md      external kit audit prompt (Claude / ChatGPT / Gemini)
CHECKLIST.md         acceptance criteria for installing into a repository
DECISIONS.md         baseline decisions of the core
CHANGELOG.md         kit changelog (Keep a Changelog / SemVer)
bootstrap.sh         idempotent application of the harness
Makefile             wrappers: help / bootstrap / dry-run / verify / audit / drift / debt / docs-lint / risk / skills / context / lint / test
.github/             OSS infrastructure: issue/PR templates, CI (check gates), release notes
tests/               regression tests on stdlib and temporary repositories (+ golden fixtures of host layouts in tests/fixtures/)
template/
  agents-sdlc-block.md   managed block for AGENTS.md
  rules/sdlc-core.md     always-on rule
  rules/sdlc-gates.md    conditional rule (gate scenarios)
  hosts/<NAME>/          host adapter: host.conf + MCP config template (trae is the reference)
  spec-package/          canonical specification package + statuses + convergence
  contracts/             role and subagent contracts (input/output/permission)
  context/               compilation of a role's context by scope
  metrics/               SDD metrics (trace completeness, gate pass rate, churn)
  tools/sdd_audit.py     read-only audit of traceability and metrics
  tools/web-legacy-scan.py  read-only scan for legacy web-stack practices
  tools/toolkit-drift.py read-only check of managed-content drift
  tools/debt-ratchet.py  debt ratchet (read-only; budget — only via --write-budget)
  tools/docs-lint.py     read-only documentation lint (broken links and tokens)
  tools/review-risk.py   read-only classification of change risk (review route)
  tools/skill-index.py   read-only skill index (advisory recommendations KEEP/REVIEW/…)
  tools/context-pack.py  read-only single-call context assembly by scope
  playbooks/*.md         test/lint/build commands by stack (incl. web.md)
  agents/egm-*.md        Goldfish-review personas (read-only)
  skill/egm-review/SKILL.md    Goldfish-review skill (design gate)
  profiles/<name>/       additional profile context (e.g. algoinsight)
  ci/*                   CI and branch protection templates
  skill/ai-sdlc-bootstrap/SKILL.md
docs/methodology/sdd-methodology.md   full SDD methodology (theory + reference implementation map)
docs/course/           training course (modules + labs + self-checks + capstone)
docs/reference/        external reference materials (reviews of third-party packs and articles)
```

## What bootstrap places into the target repository

The layout depends on the host (`--host`, default `trae`). Below is the layout for `trae`; for other
hosts, the rule/skill/MCP directories are taken from `template/hosts/<NAME>/host.conf`, and the canonical
content is placed in the neutral root (`HOST_NEUTRAL_ROOT`).

```text
<repo>/.trae/rules/sdlc-core.md       (alwaysApply)  new file
<repo>/.trae/rules/sdlc-gates.md      (conditional)  new file
<repo>/.trae/mcp.json                 merge/create the archcore server (absolute paths)
<repo>/AGENTS.md                      ai-sdlc-toolkit managed block
<repo>/.trae/ai-sdlc/playbooks/*.md   copy of polyglot playbooks
<repo>/.trae/ai-sdlc/agents/egm-*.md  Goldfish-review personas
<repo>/.trae/ai-sdlc/spec-package/*.md  specification package, traceability, evidence
<repo>/.trae/ai-sdlc/contracts/*.md   role/subagent contracts
<repo>/.trae/ai-sdlc/context/*.md     role context compilation
<repo>/.trae/ai-sdlc/metrics/*.md     SDD metrics
<repo>/.trae/ai-sdlc/hosts/           README and a snapshot of the hosts.conf registry
<repo>/.trae/ai-sdlc/manifest.json  registry of managed artifacts (SHA-256) for the drift check
<repo>/.trae/ai-sdlc/tools/sdd_audit.py  read-only audit of traceability/metrics
<repo>/.trae/ai-sdlc/tools/web-legacy-scan.py  read-only scan for legacy web-stack practices
<repo>/.trae/ai-sdlc/tools/toolkit-drift.py  read-only check of managed-content drift
<repo>/.trae/ai-sdlc/tools/debt-ratchet.py  debt ratchet (read-only, budget — only via --write-budget)
<repo>/.trae/ai-sdlc/tools/docs-lint.py  read-only lint of canonical documentation
<repo>/.trae/ai-sdlc/tools/review-risk.py  read-only classification of change risk
<repo>/.trae/ai-sdlc/tools/skill-index.py  read-only skill index (advisory)
<repo>/.trae/ai-sdlc/tools/context-pack.py  read-only single-call context assembly
<repo>/.trae/skills/egm-review/SKILL.md  Goldfish-review skill
<repo>/.gitignore                     the line .sdlc-backup-*/
<repo>/.sdlc-backup-A/                backup of affected files (state A)
```

With `--mode lite`, only `<RULES_DIR>/ai-sdlc-lite.md`, a short managed block, the
MCP config, `manifest.json`, and a line in `.gitignore` are installed; the state A backup is created as usual.

With `--with-ci`, additionally: `<repo>/.github/workflows/ai-sdlc-gates.yml` from the template.
With `--profile NAME` — additional profile context (`template/profiles/<NAME>/`);
matching rule files are augmented rather than replacing the base invariants. `NAME` is a single
path component, and a profile requires `profile.conf`. `--doc-root` is set as a relative
path inside the repository. `--baseline-target` (token `{{BASELINE_TARGET}}`) sets the target
Baseline MWG for the web stack; allowed values are `Limited availability`, `Newly available`,
`Widely available` (default — `Widely available`).

All templates and existing configs are read before any files are written. The state A backup
is created only on the first application and is not overwritten; the absence of a source
file is likewise preserved as the absence of a file in the backup. An existing CI workflow
with the same name is preserved: `--with-ci` creates it only if it is absent.
Managed paths and their parents cannot be symlinks, including for the backup:
the installer refuses before writing any files. This restriction also applies in dry-run.
Managed files with multiple hard links (`hardlink`, `st_nlink > 1`)
are also forbidden. In AGENTS, either the absence of markers or exactly one
START-before-END pair is allowed; damaged/duplicated markers cause a refusal before writing.
An existing file destination must be a regular file: FIFO and other
special types cause a refusal before opening. Before planning, the required
set (`required_groups` in `bootstrap.sh`) is checked: specification package, personas, skill,
tools, playbooks, contracts, context, metrics, and registry. An incomplete kit is not installed.
The Graphify project-install platform is set by `HOST_GRAPHIFY_PLATFORM` of the selected adapter.

## What bootstrap does NOT do

- Does not create `.archcore/` — that is a separate `archcore init` step.
- Does not touch user skills or third-party project specification directories.
  The exception is the toolkit-managed `<SKILLS_DIR>/egm-review/SKILL.md`, which is updated from the kit.
- Does not install CI without `--with-ci`; never changes branch protection automatically.
- Does not perform `commit`, `push`, `merge`, PR, or deploy.
- Does not read or write secrets; the MCP config contains only env references and absolute paths.

## Requirements

- `archcore` CLI in `PATH` (verified: v0.15.9; needed only if the host declares MCP,
  i.e. `HOST_MCP_MODE != none`).
- `python3`.
- `git` (the target directory is a working git repository).
- Optional: `graphify` (Phase 2), `shellcheck` (lint).

`bootstrap.sh` and the tools are POSIX/Python-stdlib and portable across macOS/Linux/WSL.
`Makefile` targets use `SHELL := /bin/bash` and POSIX utilities (`grep`, `mktemp`),
so on native Windows run `make` in a POSIX environment (WSL/Git Bash),
if needed with an explicit `SHELL`, or invoke `python3 -m unittest discover -s tests`
directly.

## Adoption phases

- **Phase 0:** kit (this repository).
- **Phase 1:** rules + MCP + Archcore in each repository (see [CHECKLIST.md](CHECKLIST.md)).
- **Phase 2:** Graphify (code map) and Archify (visualization), CI and branch protection.
- **Phase 3:** host hooks (`HOST_HOOKS`), multi-module topology, semantic pass.

## Updating the process

1. Edit the templates in `template/`.
   When changing the required set, sync `required_groups` in `bootstrap.sh`.
2. Run `make test` and `make verify`, then `bootstrap.sh` against the target repositories.
3. Update [DECISIONS.md](DECISIONS.md) if a decision changed.

`make test` checks regressions of all host layouts, backups, CI preservation,
symlinks, the profile, Graphify platform selection, auditor input/metadata
errors, and reproducibility of lab 03; also hardlink, AGENTS markers, subdirectory
enumeration errors, and the empty-roots metric. `make verify` requires the Archcore CLI in PATH.
It also checks special file types, an incomplete set, and Markdown example boundaries,
fail-first of the CI template with `--with-ci`, flag token validation, profile and
`--doc-root` boundaries, the template token contract, and line-ending preservation.
The tests do not start MCP servers and do not confirm
live integration of hosts with status `verify`. `make lint`, when ShellCheck is installed,
returns an error on check failure.

## How to contribute

The project is open to contributors. Before your first PR, read
[CONTRIBUTING.md](CONTRIBUTING.md) (core editing rules, local checks, commit style) and
[CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

- **Issue:** use the ready-made templates —
  [bug report / feature request](https://github.com/metaontos/ai-sdlc/issues/new/choose).
- **Pull request:** fork → branch from `main` → PR using the
  [template](.github/PULL_REQUEST_TEMPLATE.md). Direct push to `main` is forbidden; the usual
  route is a PR with green CI (check `gates`).
- **Questions and ideas:** [Discussions](https://github.com/metaontos/ai-sdlc/discussions).
- **Security:** do not open a public issue — see [SECURITY.md](SECURITY.md).

The verification commands that CI runs on every PR:

```bash
make test     # installer and tool regressions
make lint     # shellcheck bootstrap.sh
```

## License

The project is distributed under the [MIT](LICENSE) license. By submitting a contribution, you agree
that it is published under the same license.
