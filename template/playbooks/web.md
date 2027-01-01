**English** | [Русский](web.ru.md)

# Playbook: Web (browser platform)

Stack: web apps and pages where support for platform capabilities
(Baseline) matters. The install / test / lint / build commands come from the build-stack
playbook (usually [node.md](node.md)); here — the target Baseline and the guidance channel.

## Target Baseline

`{{BASELINE_TARGET}}` — the project's target Baseline: the level of platform support
the project targets.

- The value is set by the consumer when installing the contour; without it, the default
  Baseline of the current MWG set applies.
- Allowed values (Baseline statuses): `Limited availability`, `Newly available`,
  `Widely available`; any other value is rejected by the installer.
- Invariant: each guidance response addresses exactly one allowed Baseline.
- Don't invent a Baseline: the value comes from the project configuration.

## Guidance (Modern Web Guidance)

The canonical source of recommendations is Modern Web Guidance (MWG):
`https://developer.chrome.com/docs/modern-web-guidance`.

- The kit doesn't duplicate the MWG catalog: the knowledge stays in the canonical source.
- WHEN a task requests guidance, consult the canonical source and state the
  target Baseline.
- IF the source is unavailable — report an error, naming the source.

## Advisory: legacy practices

`web-legacy-scan` — a read-only advisory tool of the kit: it finds legacy practices
in web code against the list of legacy markers.

```bash
python3 {{NEUTRAL_ROOT}}/tools/web-legacy-scan.py --repo .
python3 {{NEUTRAL_ROOT}}/tools/web-legacy-scan.py --repo . --path src --json
```

- Advisory: it reports legacy practices and does **not** block the build (code `0`).
- WHEN an artifact can't be read, the result is marked as `inconclusive` and the work continues.

## Notes

- Don't duplicate the build commands here — they're in the build-stack playbook (node.md, etc.).
