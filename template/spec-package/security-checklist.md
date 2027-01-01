**English** | [Русский](security-checklist.ru.md)

# Security / privacy / licensing gate

Gate before merge: a change does not pass until secrets, privacy, and licenses are checked.
Belongs to the Verification plane. For `trivial`/`small` — reduced mode (secrets only).

## 1. Secrets

- [ ] The repository and the diff contain no secrets, tokens, keys, or private URLs.
- [ ] `.env` and files with secrets were **not read** by the agent and did not enter prompts/logs.
- [ ] The MCP config and code contain only references to environment variables, not values.

Commands (examples, verify against the stack):

```bash
gitleaks detect --no-banner || true      # сканер секретов
git diff --cached | rg -i 'api[_-]?key|secret|token|password' || true
```

## 2. Privacy (PII)

- [ ] The categories of personal data affected by the change are identified.
- [ ] There is a lawful basis for processing and a retention period.
- [ ] PII is not written to logs, metrics, or error messages.
- [ ] External calls (LLM/third parties) do not receive PII without an explicit decision.

## 3. Licenses and supply chain

- [ ] New dependencies are allowed by the project policy (license compatible).
- [ ] Dependencies are pinned (lock file); versions do not "float".
- [ ] SBOM/vulnerability scan completed (if applicable).

```bash
# примеры (сверить со стеком)
npx license-checker --summary
uv pip list --format=json | jq 'length'
```

## 4. Authority boundaries

- [ ] Write tools (production, DB, deploy, payments, permissions) — only with explicit permission.
- [ ] The agent does not expand its own authority (does not edit rules/CI bypassing the gate).
- [ ] Irreversible operations have confirmation and a rollback plan.

See role contracts: `{{NEUTRAL_ROOT}}/contracts/README.md`.

## 5. Result

The gate result is a record in the evidence bundle (the `security:` section). A found secret or
an unclosed PII issue = `BLOCK`.
