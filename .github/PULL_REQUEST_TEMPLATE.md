<!-- Thanks for the pull request. Fill in the sections below; tick what applies with [x]. -->

## What and why

<!-- Briefly: what problem the change solves and why. Do not restate the diff. -->

Closes #<!-- issue number, if any -->

## Type of change

- [ ] `feat` — new capability
- [ ] `fix` — bug fix
- [ ] `docs` — documentation
- [ ] `chore` / `refactor` / `test` — other

## What changed

<!-- Files/directories touched in the kit: bootstrap.sh, template/…, docs/…, tests/… -->

## Checklist

- [ ] `make test` is green (paste the output or link a green CI run)
- [ ] `make lint` passes (if `bootstrap.sh` changed)
- [ ] `make verify` was run if `bootstrap.sh` changed (with `archcore` in PATH)
- [ ] Template edits went into `template/`, not into a target repository
- [ ] Host-neutral tokens are used (`{{NEUTRAL_ROOT}}`, `{{RULES_DIR}}`, etc.)
- [ ] `bootstrap.sh` idempotency is preserved
- [ ] [DECISIONS.md](../DECISIONS.md) updated if a core decision changed
- [ ] [CHANGELOG.md](../CHANGELOG.md) updated (Unreleased)
- [ ] The "Included" list in [README.md](../README.md) is synced if the artifact set changed
- [ ] The diff has no secrets, personal machine paths, or stray files

## Notes for reviewers

<!-- Risks, trade-offs, what to look at most carefully. -->
