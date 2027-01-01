[English](branch-protection.md) | **Русский**

# Branch protection — требования (шаблон)

Настрой в GitHub → **Settings → Branches** для основной ветки (`main` / `master`):

- **Require a pull request before merging** — минимум 1 approval.
- **Require status checks to pass before merging** — job(ы) из workflow
  (`gates` в шаблоне `ai-sdlc-gates` или фактические checks существующего CI).
- **Require branches to be up to date before merging.**
- **Require linear history.**
- **Do not allow bypassing the above settings.**
- **Restrict who can push** — при поддержке тарифом/типом репозитория задай явный
  список разрешённых пользователей, команд и приложений. Это отдельная настройка
  доступа, не замена обязательному PR и запрету bypass.

## Локальная дисциплина (если branch protection недоступна)

- Merge — только через PR.
- CI green обязателен перед merge.
- `git push --force` в основную ветку запрещён.

## Настройка через `gh` CLI (опционально, требует подтверждения)

Выполняй из нужного клона либо задай `GH_REPO=owner/repo`. Пример для ветки `main`:
сверь имя required check с фактическим успешным запуском CI. Для matrix jobs
нужны реальные имена каждого обязательного check.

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

`restrictions: null` намеренно **не** задаёт список разрешённых push-акторов.
Если он нужен и поддерживается, замени `null` объектом с проверенными логинами
`users`, slugs `teams` и `apps`. Обязательный PR и запрет bypass из примера
продолжают действовать для акторов, имеющих право push.

Нужен второй ревьюер для approval; linear history требует squash/rebase merge.
Для приватных репозиториев GitHub Free enforcement может быть недоступен (см. D-k12
в `DECISIONS.md` исходного kit); используй локальную дисциплину и не заявляй защиту активной.

> Команда заменяет настройки защиты ветки на GitHub. Сначала прочитай существующие
> настройки, согласуй полный payload и выполняй только с явного разрешения.
> После применения проверь `gh api 'repos/{owner}/{repo}/branches/main/protection'`
> и фактическое enforcement, включая отсутствие обхода администратором.
