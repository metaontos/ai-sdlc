---
description: Lightweight AI-SDLC process for the {{PROJECT_NAME}} project
globs:
alwaysApply: true
---

# AI-SDLC Lite

Archcore stores specifications, tests confirm the result, and the project owner makes decisions. Take project specifics, launch and verification commands from `{{AGENTS_FILE}}` outside the managed block. They refine this rule, but do not cancel agreement before code or the owner's permission.

## Task size

Before changing, declare: `scope=<small|debug|standard>`.

| Size | Sign | Order |
|---|---|---|
| `small` | Text, a typo, or an edit without new behavior | Edit → checks. For code, a test first |
| `debug` | Behavior diverges from the documentation or specification | "Bug" order |
| `standard` | Behavior, a command, data format, storage, or permissions change | "Standard task" order |

If you are unsure between `small` and `standard`: ask the owner.

## Bug

1. Reproduce the bug and find the cause. Do not fix by guesswork.
2. Write a failing test, then the fix.
3. If the fix requires new behavior, move to `standard`.

## Standard task

1. **Specification.** Through Archcore, create a `spec` in status `draft`: goal, boundaries, behavior, errors, criteria `AC-1`, `AC-2`. Write only what affects the decision.
2. **Plan.** There, too, create a `plan` in status `draft`: tasks with a check for each, a test for each criterion, and an `implements` relation to the specification.
3. **Agreement.** Show the specification and plan together. Do not change code until the owner agrees. After agreement, move both documents to `accepted`.
4. **Code.** For each criterion, a failing test first, then the code. If requirements changed, stop and re-agree the specification.
5. **Check.** Re-read the diff as a stranger's: extra edits, errors, missed criteria. Run all project checks. Show the table "criterion → test → result", the diff, and what was not checked.
6. **Completion.** After acceptance, delete the plan through Archcore; keep the specification.

## Archcore

- Read and change `.archcore/` only with Archcore tools. No such folder: create it through `init_project` along with the first specification.
- Check the tools before starting the specification. No Archcore tools: do not write the specification to the chat or to a file, ask the owner to connect the `archcore` server, and stop.

## Permissions

Commit, push, merge, release, and data deletion: only with the owner's explicit permission. Agreement on the specification does not count as such permission.

Do not read `.env` and other files with secrets, and do not output their contents.

## Praxis

Praxis is not mandatory. If it is installed, use its skills for debugging and checking, but on a discrepancy follow this rule: specifications and plans only in `.archcore/`, without a `docs/staging/` folder, without a commit after each task.
