**English** | [Русский](quiz.ru.md)

# Module 05 - Self Test

Answer the questions before reading the Answers section. Questions 1–8 cover lessons 1–4; Formulating answers
in your own words is enough - check with kit if in doubt.

1. Where to make a change to the AI-SDLC process, what to do after the edit, and why can’t you edit
   the rules in the target repository instead of `template/`?

2. How does `bootstrap.sh` achieve idempotency? What statuses does a file record return?

3. List the key fields of `host.conf` and explain the purpose of `HOST_MCP_TEMPLATE` and
   `HOST_MCP_MODE`.

4. Where should the host MCP config template be located and how should the path in
   `HOST_MCP_TEMPLATE` be specified?

5. What two conditions give fail-first in `bootstrap.sh` when choosing a host/layout?

6. How does the `--profile NAME` profile work? What happens with an unknown profile?

7. What needs to be done when changing the core (`sdlc-core.md`/`sdlc-gates.md`) so as not to
   break portability and decision history?

8. Can playbooks contain "made up" commands if the stack marker is not found?

## Answers

1. The sole owner of the templates is `template/`. Edit the templates there, then run
   `bootstrap.sh` against the target repositories (idempotently); if the core solution changes,
   update `DECISIONS.md` (METHODOLOGY §9). You cannot edit the target repository: the edit will not
   go into the template, will not be distributed to other repositories, and will be overwritten by
   the next run.

2. Via `write_text`, which first compares the contents and returns `created | updated | unchanged`;
   with a constant source, repeated runs do not change the tree. `make verify` is built on this.

3. `HOST_NAME`, `HOST_STATUS`, `HOST_NEUTRAL_ROOT`, `HOST_RULES_DIR`, `HOST_SKILLS_DIR`,
   `HOST_MCP_PATH`, `HOST_MCP_TEMPLATE`, `HOST_MCP_MODE`, `HOST_MCP_JSON_KEY`,
   `HOST_MCP_JSON_UNION`, as well as `HOST_SUBAGENTS`, `HOST_HOOKS`, `HOST_GRAPHIFY_PLATFORM` (if
   the profile includes Graphify). `HOST_MCP_TEMPLATE` specifies the MCP config template (path
   relative to `template/`); `HOST_MCP_MODE` selects the MCP announcement method - `merge-json`,
   `write-file` or `none`.

4. The MCP config template lies **inside the host directory** (`template/hosts/<NAME>/…`), and
   `HOST_MCP_TEMPLATE` specifies the path **relative to `template/`** (for example
   `hosts/trae/mcp.json.tmpl`).

5. Unknown host (not in `hosts.conf` or no `template/hosts/<NAME>/` directory); absence of MCP
   template with `HOST_MCP_MODE != none`. Both - before writing to the target repository.

6. The profile is activated by the `--profile NAME` flag: `template/profiles/<NAME>/rules/*.md`
   complements the basic rules (sections of the same name are added without a second YAML header),
   and `profile.conf` specifies `DOC_ROOT_DEFAULT` and `RUN_GRAPHIFY_INSTALL`. Unknown profile -
   fail-first, no entry.

7. Use host-neutral tokens (`{{NEUTRAL_ROOT}}`, `{{RULES_DIR}}`, `{{SKILLS_DIR}}`, etc.) instead of
   host-specific paths; update `DECISIONS.md` (core solutions) and `CHANGELOG.md`; drive away
   `make test`, `make verify` and `make lint`, maintaining idempotency; `make verify` requires
   Archcore CLI in `PATH`; do not add forward-compat stubs “for the future”.

8. No. Playbook rule: do not invent commands - first determine the stack using marker files; if the
   token is not found, report that the stack is undefined.

Check the answers with kit: `bootstrap.sh`, `template/hosts/README.md`, `template/profiles/` and
`DECISIONS.md` - they are a source of facts about the layout, profiles and core solutions.
