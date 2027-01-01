**English** | [Русский](PROMPT.ru.md)

# Prompt for a new chat

Copy the block below into a new chat of the host agent, **opened in the target repository**, and substitute the
absolute path to the repository in the `Target repository` line.

---

```text
Adopt AI-SDLC (host-agent rules + Archcore) in this project.

The process kit is located here:
<PATH_TO_AI_SDLC>

Target repository: <ABSOLUTE_PATH_TO_REPO>

What to do:
1. Read <PATH_TO_AI_SDLC>/ONBOARDING.md
   and follow it as a runbook — it is the main one.
2. Read <PATH_TO_AI_SDLC>/METHODOLOGY.md,
   to understand the process (layers, workflow, gates, phases).
3. Perform the preflight and recon from ONBOARDING.md, show me the discovered parameters
   (PROJECT_NAME, DOC_ROOT, stacks, existing host harness) and wait for confirmation.
4. Apply the harness via bootstrap.sh (first --dry-run, show the plan), then
   initialize Archcore (`archcore init`) and verify against CHECKLIST.md.
   The default host is trae; if needed, specify `--host <NAME>` (see template/hosts/).
   For a small project with a single owner, suggest `--mode lite` (see ONBOARDING.md);
   I choose the mode.
   Other optional flags: `--profile NAME`, `--doc-root PATH`, `--baseline-target BL`,
   `--project-name NAME`, `--no-backup` (do not save the state A backup).

Constraints:
- Do not perform commit / push / merge / PR / deploy without my explicit permission.
- Do not read .env or files with secrets.
- Do not touch user skills/specs/documents; the exception is the toolkit-managed
  <SKILLS_DIR>/egm-review/SKILL.md, which is updated from the kit.
```

---

Replace `<PATH_TO_AI_SDLC>` with the actual path to the kit (in both lines — `ONBOARDING.md` and
`METHODOLOGY.md`). The prompt contains no secrets and no paths outside the kit and the target repo.
