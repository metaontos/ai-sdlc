---
name: ai-sdlc-bootstrap
description: Bootstrap AI-SDLC (host-agent rules + Archcore) into the current git repository via the portable ai-sdlc kit. Use when the user asks to "bootstrap AI-SDLC", "set up AI-SDLC", "AI-SDLC onboarding", or provides a link to the ai-sdlc kit with a prompt.
---

# AI-SDLC bootstrap

Bootstraps the portable AI-SDLC contour into a target git repository from the `ai-sdlc` kit.
The contour is agent-agnostic: the layout is set by the host adapter (`--host`, defaults to `trae`).

## Kit location

The kit path is set by the user (`<PATH_TO_AI_SDLC>`); in the commands below it is denoted `<kit>`.
If the path is unknown, ask the user for it.

## Skill installation (one time)

```bash
cp -R <kit>/template/skill/ai-sdlc-bootstrap <SKILLS_DIR>
```

`<SKILLS_DIR>` is the procedures/skills directory of the chosen host (for TRAE — `~/.trae/skills/`,
for Codex/generic — `<repo>/.agents/skills/`, see `template/hosts/README.md`).

## Workflow

1. Read `<kit>/ONBOARDING.md` and follow it as the runbook — it is authoritative.
2. Determine the target repository (defaults to the current working directory).
3. Run the preflight: `archcore --version` (needed when `HOST_MCP_MODE != none`),
   `python3 --version`, `git -C <repo> rev-parse --is-inside-work-tree`.
4. Perform recon: stacks, `DOC_ROOT`, the existing contour of the installed host, CI presence.
5. Confirm the parameters with the user (including `HOST` and the `full`/`lite` mode; see `template/hosts/README.md`).
6. Run `<kit>/bootstrap.sh --repo <repo> [--host <NAME>] [--mode full|lite] --dry-run`, show the plan, then apply.
7. Initialize Archcore: `archcore init` in the repository (creates `.archcore/`).
8. Verify against `<kit>/CHECKLIST.md` and report the result.

## Prohibitions

- Do not run `commit` / `push` / `merge` / PR / deploy without explicit permission.
- Do not read `.env` or files with secrets.
- Do not touch the user's skills/specs/documents of the installed host.
  Exception — toolkit-managed `<SKILLS_DIR>/egm-review/SKILL.md`, updated from the kit.
