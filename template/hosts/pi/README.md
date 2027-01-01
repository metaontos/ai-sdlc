**English** | [Русский](README.ru.md)

# pi agent host — adapter notes (VERIFY)

The pi agent layout has not been confirmed by a live adoption. The harness is placed
host-neutrally and wired in via `AGENTS.md`:

- Persistent instructions: `AGENTS.md` (managed block `ai-sdlc-toolkit`) + `.ai-sdlc/rules/*.md`.
- Procedures/skill: `.pi/skills/` (matches `graphify install --platform pi`).
- Goldfish personas: `.ai-sdlc/agents/egm-*.md`.
- Playbooks: `.ai-sdlc/playbooks/`.
- MCP: the format for pi agent is **not confirmed**, so `HOST_MCP_MODE=none` — the harness
  is laid out without declaring an MCP server. Reference configuration after verification:
  `{ command: <ARCHCORE_BIN>, args: ["mcp", "--project", "<REPO_PATH>"] }`.

Before adoption: confirm the instructions path, the MCP mechanism, and the availability of the
isolated-subagents tool (needed for the design gate). Without subagents, the design gate
halts work (the review is not replaced by reasoning in a shared context).
