**English** | [Русский](lab.ru.md)

# Module 05 - Lab: New Host Adapter and Profile

## Goal

Add a new host adapter (for example `mytool`) and profile to the kit, roll out the harness into the
sandbox in preview mode, make sure that the layout is correct, and the unknown host fails first.

## Preparation

- Kit = `<PATH_TO_AI_SDLC>`.
- Sandbox `$SANDBOX` = `/tmp/ai-sdlc-sandbox` - git repository.
- In `PATH`: `bash`, `git`, `python3`, `grep`, `sed`, `archcore`.

```bash
export KIT=<PATH_TO_AI_SDLC>
export SANDBOX=/tmp/ai-sdlc-sandbox
test -d "$SANDBOX" || { git init -q "$SANDBOX"; git -C "$SANDBOX" commit -q --allow-empty -m init; }
cd "$KIT"
```

Read: `template/hosts/README.md`, `template/hosts/pi/host.conf`, `template/hosts/trae/host.conf`,
`template/hosts/hosts.conf`.

## Steps

1. Copy the adapter blank: `cp -R template/hosts/pi template/hosts/mytool`.

2. Fill in `template/hosts/mytool/host.conf` for your host (values - check with host
   documentation):

   ```text
   HOST_NAME=mytool
   HOST_STATUS=verify
   HOST_NEUTRAL_ROOT=.mytool/ai-sdlc
   HOST_RULES_DIR=.mytool/rules
   HOST_SKILLS_DIR=.mytool/skills
   HOST_MCP_PATH=.mytool/mcp.json
   HOST_MCP_TEMPLATE=hosts/mytool/mcp.json.tmpl
   HOST_MCP_MODE=merge-json
   HOST_MCP_JSON_KEY=mcpServers
   HOST_SUBAGENTS=verify
   HOST_HOOKS=verify
   ```

   If the profile includes Graphify, add `HOST_GRAPHIFY_PLATFORM` with the platform that the
   installed `graphify install --help` actually supports. Graphify is disabled for this lab.

3. Place the MCP config template **inside the host directory** (path in `HOST_MCP_TEMPLATE` is
   relative to `template/`):

   ```bash
   printf '{\n  "mcpServers": {\n    "archcore": {\n      "command": "{{ARCHCORE_BIN}}",\n      "args": ["mcp", "--project", "{{REPO_PATH}}"]\n    }\n  }\n}\n' > template/hosts/mytool/mcp.json.tmpl
   ```

4. Add the hostname to the registry:

   ```bash
   sed -i.bak 's/^HOSTS="\(.*\)"/HOSTS="\1 mytool"/' template/hosts/hosts.conf
   grep '^HOSTS=' template/hosts/hosts.conf   # expected: ... pi mytool"
   rm -f template/hosts/hosts.conf.bak
   ```

5. Add a profile with an additional rules section (without the second YAML header):

   ```bash
   mkdir -p template/profiles/mytool/rules
   printf 'DOC_ROOT_DEFAULT=docs\nRUN_GRAPHIFY_INSTALL=0\n' > template/profiles/mytool/profile.conf
   printf '# Профиль mytool\n\nДокументация проекта находится в docs; общие гейты сохраняются.\n' > template/profiles/mytool/rules/sdlc-core.md
   ```

6. Check the layout preview and the cleanliness of the sandbox (dry-run does not write anything):

   ```bash
   ./bootstrap.sh --repo "$SANDBOX" --host mytool --profile mytool --dry-run
   ls -A "$SANDBOX" | grep -v '^.git$' || echo "песочница чиста"
   ```

   The paths must match `host.conf` (`.mytool/rules`, `.mytool/ai-sdlc/...`).

7. Check fail-first (no writing should occur):

   ```bash
   ./bootstrap.sh --repo "$SANDBOX" --host nosuchhost --dry-run; echo "exit=$?"
   ```

   An error and a non-zero exit code are expected. Then temporarily clear `HOST_MCP_TEMPLATE` at
   `HOST_MCP_MODE != none` and repeat dry-run - also a failure; return the value back.

8. Run the kit checks:

   ```bash
   make lint
   make test
   make verify
   ```

   `make verify` checks: dry-run clean → apply+baseline → reapply (idempotency) → tree. Archcore
   CLI is required in `PATH`; these tests do not prove that the new host's MCP integration is
   working.

9. Remove experimental artifacts if the adapter was only for training:

   ```bash
   rm -rf template/hosts/mytool template/profiles/mytool
   sed -i.bak 's/ mytool//' template/hosts/hosts.conf && rm -f template/hosts/hosts.conf.bak
   ```

## Expected result

- New adapter `template/hosts/mytool/` with correct `host.conf` and MCP template inside the
  directory.
- Hostname added to `hosts.conf`; the profile complements the basic rule without replacing the
  core.
- `--dry-run` shows the neutral root of `.mytool/ai-sdlc` and does not write to the sandbox.
- An unknown host and the absence of an MCP template result in fail-first with a non-zero code.
- `make verify` is green, the tree is idempotent.

## Readiness criteria

- [ ] `host.conf` is full; `HOST_STATUS=verify`, `HOST_MCP_TEMPLATE` - path relative to
      `template/`.
- [ ] The MCP config template is located inside the host directory.
- [ ] Hostname added to `hosts.conf`.
- [ ] `--dry-run` puts the harness into a neutral root and leaves no files.
- [ ] `--host nosuchhost` crashes fail-first (non-zero code, recording not completed).
- [ ] The absence of an MCP template with `HOST_MCP_MODE != none` fails first.
- [ ] `make lint`, `make test` and `make verify` pass; repeated apply is idempotent.
- [ ] Experimental files are not left in the kit unnecessarily.
