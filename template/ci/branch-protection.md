**English** | [Русский](branch-protection.ru.md)

# Branch protection — requirements (template)

Configure in GitHub → **Settings → Branches** for the main branch (`main` / `master`):

- **Require a pull request before merging** — at least 1 approval.
- **Require status checks to pass before merging** — the job(s) from the workflow
  (`gates` in the `ai-sdlc-gates` template or the actual checks of the existing CI).
- **Require branches to be up to date before merging.**
- **Require linear history.**
- **Do not allow bypassing the above settings.**
- **Restrict who can push** — where the plan/repository type supports it, set an explicit
  list of allowed users, teams, and apps. This is a separate access setting, not a
  replacement for the mandatory PR and the bypass prohibition.

## Local discipline (if branch protection is unavailable)

- Merge only via PR.
- CI green is required before merge.
- `git push --force` to the main branch is forbidden.

## Configuration via the `gh` CLI (optional, requires confirmation)

Run from the desired clone or set `GH_REPO=owner/repo`. Example for the `main` branch:
verify the required check name against an actual successful CI run. For matrix jobs,
you need the real names of each required check.

```bash
gh api --method PUT 'repos/{owner}/{repo}/branches/main/protection' --input - <<'JSON'
{
  "required_status_checks": {
    "strict": true,
    "contexts": ["gates"]
  },
  "enforce_admins": true,
  "required_pull_request_reviews": {
    "dismiss_stale_reviews": true,
    "required_approving_review_count": 1,
    "bypass_pull_request_allowances": {
      "users": [],
      "teams": [],
      "apps": []
    }
  },
  "required_linear_history": true,
  "allow_force_pushes": false,
  "allow_deletions": false,
  "restrictions": null
}
JSON
```

`restrictions: null` intentionally does **not** set a list of allowed push actors.
If one is needed and supported, replace `null` with an object containing verified `users`
logins, `teams` slugs, and `apps`. The mandatory PR and the bypass prohibition from the
example continue to apply to actors with push rights.

A second reviewer is needed for approval; linear history requires squash/rebase merge.
For private repositories on GitHub Free, enforcement may be unavailable (see D-k12
in the source kit's `DECISIONS.md`); use local discipline and do not claim protection is active.

> The command replaces the branch protection settings on GitHub. First read the existing
> settings, agree on the full payload, and run only with explicit permission.
> After applying, verify `gh api 'repos/{owner}/{repo}/branches/main/protection'`
> and the actual enforcement, including the absence of an admin bypass.
