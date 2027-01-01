**English** | [Русский](lab.ru.md)

# Lab 00: Explore a target repository

## Goal

Create a sandbox repository and perform read-only recon: gather facts about the
repository **without changing it**. Record the findings in a structured report.

## Setup

- The kit is available at the absolute path `<PATH_TO_AI_SDLC>`.
- Git is installed.
- Read the read-only recon section of [ONBOARDING.md](../../../ONBOARDING.md).

Set the variables used in this lab:

```bash
export SANDBOX=/tmp/ai-sdlc-sandbox
export KIT=<PATH_TO_AI_SDLC>
```

## Steps

1. Create a Git sandbox and add sample files for stack detection, `DOC_ROOT`, and `.trae/`.
   The command deletes any existing sandbox at `$SANDBOX`, so use a disposable path:

   ```bash
   rm -rf "$SANDBOX" && mkdir -p "$SANDBOX" && cd "$SANDBOX"
   git init -q
   printf '{\n  "name": "sandbox"\n}\n' > package.json
   mkdir -p docs/spec .trae/skills
   printf '# spec\n' > docs/spec/README.md
   printf '# AGENTS\n' > AGENTS.md
   git add -A && git commit -qm "init sandbox"
   ```

2. Consult `ONBOARDING.md` as the authoritative source for the recon procedure:

   ```bash
   sed -n '26,48p' "$KIT/ONBOARDING.md"
   ```

3. Identify the technology stacks without changing any files:

   ```bash
   ls -A "$SANDBOX"
   ls "$SANDBOX"/package.json "$SANDBOX"/pyproject.toml "$SANDBOX"/Package.swift 2>/dev/null
   ```

4. Determine `DOC_ROOT`: the first existing candidate from the host adapter's
   `HOST_DOC_ROOT_CANDIDATES`. The default search order is `docs/spec`, then `docs`:

   ```bash
   for c in docs/spec docs; do
     [ -d "$SANDBOX/$c" ] && { echo "DOC_ROOT=$c"; break; }
   done
   ```

5. Inspect the existing `.trae/*` entries without modifying them:

   ```bash
   ls -A "$SANDBOX/.trae" 2>/dev/null
   ```

6. Look for managed block markers in `AGENTS.md`, and check whether CI and Archcore are present:

   ```bash
   grep -l "ai-sdlc-toolkit:start" "$SANDBOX/AGENTS.md" 2>/dev/null
   ls -A "$SANDBOX/.github/workflows" 2>/dev/null
   [ -d "$SANDBOX/.archcore" ] && echo "archcore: есть" || echo "archcore: нет"
   ```

7. Confirm that recon did not change anything: Git status should produce no output.

   ```bash
   git -C "$SANDBOX" status --porcelain
   ```

8. Write the recon report inside the sandbox. This is the only write during recon,
   and it takes place outside the kit repository:

   ```bash
   cat > "$SANDBOX/RECON.md" <<EOF
   PROJECT_NAME: $(basename "$SANDBOX")
   REPO_PATH:    $SANDBOX
   DOC_ROOT:     docs/spec
   Стеки:        node (package.json)
   .trae/*:      есть (.trae/skills)
   AGENTS.md:    есть, без маркеров ai-sdlc-toolkit
   CI:           нет
   Archcore:     нет
   EOF
   cat "$SANDBOX/RECON.md"
   ```

## Expected result

- The sandbox at `/tmp/ai-sdlc-sandbox` is a Git repository with one commit.
- No kit files have changed.
- The report records the detected stacks, `DOC_ROOT` (`docs/spec`), `.trae/*` contents,
  `AGENTS.md`, CI, and Archcore.
- After sandbox setup and before step 8, `git status --porcelain` produces no output.

## Completion criteria

- [ ] `git -C "$SANDBOX" rev-parse --is-inside-work-tree` returns `true`.
- [ ] `DOC_ROOT` is the first existing candidate, `docs/spec`.
- [ ] Existing `.trae/*` entries are documented and their contents are **unchanged**.
- [ ] The report notes that `AGENTS.md` has no `ai-sdlc-toolkit:start/end` markers.
- [ ] The report includes all keys: `PROJECT_NAME`, `REPO_PATH`, `DOC_ROOT`, stacks,
      `.trae/*`, `AGENTS.md`, `CI`, `Archcore`.
- [ ] Git status at step 7 produces no output: recon made no changes.
- [ ] No kit files have changed.
