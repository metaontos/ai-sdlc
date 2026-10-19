# Branch protection — требования (шаблон)

Настрой в GitHub → **Settings → Branches** для основной ветки (`main` / `master`):

- **Require a pull request before merging** — минимум 1 approval.
- **Require status checks to pass before merging** — job(ы) из workflow
  (`ai-sdlc-gates` или существующий CI проекта).
- **Require branches to be up to date before merging.**
- **Require linear history.**
- **Do not allow bypassing the above settings.**
- **Restrict who can push** — запрет прямой записи в основную ветку.

## Локальная дисциплина (если branch protection недоступна)

- Merge — только через PR.
- CI green обязателен перед merge.
- `git push --force` в основную ветку запрещён.

## Настройка через `gh` CLI (опционально, требует подтверждения)

```bash
gh api -X PUT repos/:owner/:repo/branches/main/protection \
  -f required_status_checks.strict=true \
  -f 'required_status_checks.contexts[]=ai-sdlc-gates' \
  -f enforce_admins=true \
  -f required_pull_request_reviews.required_approving_review_count=1 \
  -f restrictions=
```

> Эти команды меняют настройки репозитория на GitHub — выполняй только с явного разрешения.
