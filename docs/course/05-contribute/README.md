**English** | [Русский](README.ru.md)

# Module 05 – Development kit (contributor)

A module for those who change **the kit itself**, and not the target repository: edits templates,
adds a host adapter or profile, updates the process core. The important thing here is not to
break portability and idempotency. Kit = `<PATH_TO_AI_SDLC>`.

## Learning Objectives

After the module you:

- understand that the only owner of process templates is `template/`, and process editing is done
  there, and not in the target repository;
- know how to assemble a new host adapter `template/hosts/<NAME>/` with the correct `host.conf`;
- understand the mechanics of profiles (`--profile`) and playbooks by stacks;
- safely change the core: host-neutral tokens, update `DECISIONS.md`/`CHANGELOG.md`, save `make
  verify`.

## Prerequisites

- Completed module [04](../04-governance/README.md): gate, contracts, observability.
- Kit cloned locally; in `PATH`: `bash`, `git`, `python3`, `grep`, `sed`, `archcore`.
- Sandbox `$SANDBOX` = `/tmp/ai-sdlc-sandbox` - git repository for testing rollout.
- Optional: `shellcheck` (for `make lint`).
- Read: [README.md](../../../README.md), [METHODOLOGY.md](../../../METHODOLOGY.md) §9, §13,
  [DECISIONS.md](../../../DECISIONS.md), [CHANGELOG.md](../../../CHANGELOG.md).

## Lesson 1. How the edit kit works

**Single owner of templates.** `template/` - the only source of process templates (consolidation
kits, D-k10). Changing the process is editing `template/`, then **rolling** `bootstrap.sh` to the
target repositories. You cannot edit the target repository instead of the template: the next run
will overwrite the edit, and the edit itself will not get to other repositories.

Procedure for changing the process (METHODOLOGY §9):

1. edit templates in `template/`;
2. run `bootstrap.sh` through target repositories (idempotent);
3. update [DECISIONS.md](../../../DECISIONS.md) if the core solution has changed.

**Idempotency.** `bootstrap.sh` writes files through `write_text`, which returns `created | updated
| unchanged`; running again without changing the source does not change the tree. This is what the
acceptance (CHECKLIST) and the purpose of `make verify` are based on.

**Checks.** From the kit catalog:

```bash
make test     # regression tests, including profiles, auditor inputs, and lab reproducibility
make verify   # dry run, apply and record baseline, then reapply (requires Archcore CLI)
make lint     # run ShellCheck on bootstrap.sh if installed
make audit REPO=/abs/path   # read-only traceability and metrics audit
```

`make verify` requires `archcore` in PATH: bootstrap checks for the presence of a CLI and includes
its path in the MCP configuration. `archcore init` is performed separately. `make test` isolates
external CLIs in test fixtures and does not confirm live MCP connections.

## Lesson 2: Add a Host Adapter

harness agent-agnostic: `template/hosts/<NAME>/host.conf` (`KEY=VALUE`) specifies the layout, and
the canonical content (spec-package, contracts, context, metrics, tools, agents, playbooks, hosts)
is placed in the neutral root. Order (from [hosts/README.md](../../../template/hosts/README.md)):

1. Copy `template/hosts/pi/` as a template.
2. Fill in `host.conf` (reference - [trae/host.conf](../../../template/hosts/trae/host.conf)):

   ```text
   HOST_NAME            host name (same as the directory name)
   HOST_GRAPHIFY_PLATFORM Graphify platform for RUN_GRAPHIFY_INSTALL=1
   HOST_STATUS          reference | verify
   HOST_NEUTRAL_ROOT    canonical content destination (.ai-sdlc)
   HOST_RULES_DIR       rule files directory (.ai-sdlc/rules)
   HOST_SKILLS_DIR      procedures and skills directory (.ai-sdlc/skills)
   HOST_MCP_PATH        MCP configuration path in the target repository
   HOST_MCP_TEMPLATE    MCP configuration template (path relative to template/)
   HOST_MCP_MODE        merge-json | write-file | none
   HOST_MCP_JSON_KEY    (merge-json) server container key: mcpServers | mcp
   HOST_MCP_JSON_UNION  (merge-json, optional) list-valued keys to merge
   HOST_SUBAGENTS       yes | no | verify
   HOST_HOOKS           <phase/mechanism>
   ```

3. If MCP is declared as a file, put the template **inside the host directory** and specify it in
   `HOST_MCP_TEMPLATE` as a path **relative to `template/`** (for example
   `hosts/mytool/mcp.json.tmpl`), specify `HOST_MCP_MODE`. Absence of a pattern with `HOST_MCP_MODE
   != none` - **fail-first** before any entries.
4. Add the hostname to the registry [hosts.conf](../../../template/hosts/hosts.conf):

   ```text
   HOSTS="trae codex opencode pi mytool"
   ```

5. Flag `HOST_STATUS=verify` until the layout is tested on a live host.

**Fail-first behavior** (bootstrap.sh): unknown host (not in `hosts.conf` or no directory) - error
before writing to the target repository; absence of `host.conf` - error; missing MCP template with
`HOST_MCP_MODE != none` is an error.

## Lesson 3. Profiles and playbooks

**Profile** expresses the specifics of a family of projects and is activated by the `--profile
NAME` flag:

- `template/profiles/<NAME>/rules/*.md` are superimposed **on top** of the base rules
  (`template/rules/*.md`); the file of the same name is supplemented with a profile section at the
  end, general rules and invariants are not replaced;
- `template/profiles/<NAME>/profile.conf` sets the defaults `DOC_ROOT_DEFAULT` and
  `RUN_GRAPHIFY_INSTALL`.

Example - [algoinsight/profile.conf](../../../template/profiles/algoinsight/profile.conf):
`DOC_ROOT_DEFAULT=docs`, `RUN_GRAPHIFY_INSTALL=1`; the profile complements `rules/sdlc-core.md`
(locus, glossary, wording “multiple repositories”) and corresponds to the bricks/prediction/engine,
`topology=multi-module`, auto-`graphify install` family. The platform is taken from the
`HOST_GRAPHIFY_PLATFORM` adapter; its absence when requesting Graphify is fail-first. The
additional section of the rule of the same name does not contain a second YAML header.

Unknown profile - **fail-first**, without writing to the target repository (`--profile` is checked
before mutations). The order of application in bootstrap: first the basic rules, then the `*.md`
profile.

**Playbooks by stacks** - `template/playbooks/{python,node,ios,android,kotlin-jvm,web}.md`; These
are cheat sheets for the test/lint/build/typecheck commands (for the web - target Baseline MWG and
legacy advisory scan). Rules ([playbooks/README.md](../../../template/playbooks/README.md)): first
determine the stack by marker files; in a monorepo, run from the root of the module; **don't make
up commands** - if the token is not found, report that the stack is not defined.

## Lesson 4. Safely modifying the core

Core edits (`rules/sdlc-core.md`, `rules/sdlc-gates.md`, managed block `agents-sdlc-block.md`)
should not depend on the host.

- **Host-neutral tokens.** Use `{{NEUTRAL_ROOT}}`, `{{RULES_DIR}}`, `{{SKILLS_DIR}}` (as well as
  `{{DOC_ROOT}}`, `{{PROJECT_NAME}}`, `{{REPO_PATH}}`, `{{ARCHCORE_BIN}}`, `{{BASELINE_TARGET}}`,
  `{{HOST}}`, `{{HOST_STATUS}}`) in templates. The adapter will substitute the values from
  `host.conf`; There should be no host-specific paths in the rules.
- **Update solution documents.** Core solution - in [DECISIONS.md](../../../DECISIONS.md)
  (numbering `D-kN`), composition/behavior change - in [CHANGELOG.md](../../../CHANGELOG.md) (Keep
  a Changelog / SemVer).
- **Don't break `verify`.** After editing, run `make verify` and `make lint`; idempotency is a
  core invariant (see the section “Core invariant” in DECISIONS.md), do not violate it (single
  JSON format under `merge-json`, deterministic records).
- **Do not introduce forward-compat stubs.** Do not add empty abstractions/branches “for the
  future”: the mechanism is introduced to meet a real need, otherwise the untestable surface will
  grow.
- Change the gate behavior - synchronize `sdlc-gates.md` and §4
  [METHODOLOGY.md](../../../METHODOLOGY.md).

## Key artifacts and links

| Artifact | Path to kit | Purpose |
| --- | --- | --- |
| Rolling script | [bootstrap.sh](../../../bootstrap.sh) | idempotent use of harness |
| Check wrappers | [Makefile](../../../Makefile) | help/bootstrap/dry-run/verify/audit/lint/test |
| Host Registry | [template/hosts/hosts.conf](../../../template/hosts/hosts.conf) | list of supported hosts |
| Host Contract | [template/hosts/README.md](../../../template/hosts/README.md) | fields `host.conf`, order of addition |
| Adapter reference | [template/hosts/trae/host.conf](../../../template/hosts/trae/host.conf) | TRAE (reference) |
| Adapter blank | [template/hosts/pi/](../../../template/hosts/pi) | status `verify` |
| Profile | [template/profiles/algoinsight/profile.conf](../../../template/profiles/algoinsight/profile.conf) | profile example |
| Playbooks | [template/playbooks/README.md](../../../template/playbooks/README.md) | stack commands |
| Decisions and changes | [DECISIONS.md](../../../DECISIONS.md), [CHANGELOG.md](../../../CHANGELOG.md) | process core |
| Acceptance | [CHECKLIST.md](../../../CHECKLIST.md) | installation criteria |
| Core kit | [README.md](../../../README.md), [METHODOLOGY.md](../../../METHODOLOGY.md) | §9, §11, §13 |
| Adjacent module | [../04-governance/README.md](../04-governance/README.md) | gate and observability |

## Common mistakes

- Edit the target repository instead of `template/` - the edit is not transferred and is
  overwritten by the run.
- Forgetting to add the hostname to `hosts.conf` or not specifying `HOST_MCP_TEMPLATE` -
  `fail-first`.
- Place the MCP config template outside the host directory or specify a path not relative to
  `template/`.
- Set `HOST_STATUS=reference` to an adapter that has not been tested on a live host (you need
  `verify`).
- Leave host-specific paths in `sdlc-core.md`/`sdlc-gates.md` instead of tokens.
- Change the behavior of a process without writing to `DECISIONS.md`/`CHANGELOG.md`.
- Introduce abstractions “for the future”, breaking idempotency or complicating the unverifiable.
- Invent commands in the playbook instead of the “stack not defined” message.
