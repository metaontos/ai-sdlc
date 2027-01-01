**English** | [Русский](lab.ru.md)

# Lab 01: Install the harness

## Goal

Install the `ai-sdlc` harness in the sandbox with the `trae` host, initialize Archcore,
and confirm idempotency by running bootstrap again.

## Setup

- Complete [Lab 00](../00-orientation/lab.md) to create the sandbox.
- Verify that `archcore --version`, `python3 --version`, and `git` work.

```bash
export SANDBOX=/tmp/ai-sdlc-sandbox
export KIT=<PATH_TO_AI_SDLC>
```

## Steps

1. Run the preflight checks. If any command fails, stop and fix the issue:

   ```bash
   archcore --version
   python3 --version
   git -C "$SANDBOX" rev-parse --is-inside-work-tree
   test -f "$KIT/bootstrap.sh" && echo "kit ok"
   ```

2. Preview the installation plan without writing any files:

   ```bash
   "$KIT/bootstrap.sh" --repo "$SANDBOX" --host trae --dry-run
   ```

3. Confirm that the dry run did not modify the repository:

   ```bash
   git -C "$SANDBOX" status --porcelain
   ```

4. Install the harness with the `trae` host. The installer detects `docs/spec` as `DOC_ROOT`:

   ```bash
   "$KIT/bootstrap.sh" --repo "$SANDBOX" --host trae
   ```

5. Use `git status` to inspect the files created or changed: rules, the MCP configuration,
   `AGENTS.md`, canonical content, `.gitignore`, and `.sdlc-backup-A/`:

   ```bash
   git -C "$SANDBOX" status --short
   ```

6. Initialize the canonical documentation root:

   ```bash
   cd "$SANDBOX" && archcore init
   ls -A "$SANDBOX/.archcore"
   ```

7. Check that the `archcore` MCP server uses absolute paths for `command` and `--project`:

   ```bash
   python3 -c "import json,sys; d=json.load(open('$SANDBOX/.trae/mcp.json')); print(json.dumps(d.get('mcpServers',{}).get('archcore',{}), ensure_ascii=False, indent=2))"
   ```

8. Verify idempotency. Commit the installation in the sandbox, then run bootstrap again
   and check that the working tree is unchanged:

   ```bash
   git -C "$SANDBOX" add -A && git -C "$SANDBOX" commit -qm "install ai-sdlc contour"
   "$KIT/bootstrap.sh" --repo "$SANDBOX" --host trae
   git -C "$SANDBOX" status --porcelain    # expect no output
   ```

9. List the files in the installed harness:

   ```bash
   cd "$SANDBOX" && find .trae AGENTS.md .gitignore -maxdepth 4 -not -path '*/.git/*' | sort
   ```

## Expected result

- After installation, the repository contains `.trae/rules/sdlc-core.md` and `sdlc-gates.md`,
  `.trae/mcp.json` with the `archcore` server, `.trae/ai-sdlc/*` (playbooks, agents, spec-package,
  contracts, context, metrics, tools, hosts), `.trae/skills/egm-review/SKILL.md`,
  a managed block in `AGENTS.md`, a `.sdlc-backup-*/` entry in `.gitignore`, and the
  `.sdlc-backup-A/` directory.
- `archcore init` creates `.archcore/`.
- After a second bootstrap run, `git status --porcelain` produces no output.
- User skills and `docs/spec/` are unchanged. The kit updates the toolkit-managed
  `.trae/skills/egm-review/SKILL.md` file.

## Completion criteria

- [ ] Preflight checks pass: Archcore, Python 3, the Git repository, and the kit are available.
- [ ] `--dry-run` leaves the working tree unchanged.
- [ ] Installation creates both rule files and the MCP configuration with the `archcore` server.
- [ ] `AGENTS.md` contains the `ai-sdlc-toolkit:start/end` markers.
- [ ] `.gitignore` contains `.sdlc-backup-*/`, and the `.sdlc-backup-A/` directory exists.
- [ ] `archcore init` creates `.archcore/`.
- [ ] The `archcore` MCP server uses absolute paths for `command` and `--project`.
- [ ] A second bootstrap run leaves the working tree unchanged (`git status --porcelain` is empty).
- [ ] User skills and existing project specification directories are unchanged. The exception
      is the toolkit-managed `.trae/skills/egm-review/SKILL.md` file.
