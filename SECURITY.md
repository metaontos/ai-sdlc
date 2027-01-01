**English** | [Русский](SECURITY.ru.md)

# Security Policy

## Supported versions

Security fixes are released for the current `0.1.x` line (see [VERSION](VERSION) and
[CHANGELOG.md](CHANGELOG.md)). Older versions are not supported.

| Version | Support |
|---|---|
| 0.1.x | ✅ |

## How to report a vulnerability

**Do not open a public issue** for security problems — this discloses the details before
the fix.

Use the private GitHub channel:
[Security → Report a vulnerability](https://github.com/metaontos/ai-sdlc/security/advisories/new)
(GitHub Security Advisories). If the channel is unavailable, write to the maintainer `@metaontos` and
ask for a private way to get in touch, without publishing the details.

Please include:

- a brief description and an impact assessment;
- the affected version/commit;
- a minimal reproduction (commands, input files, environment: OS, `python3`, `bash`);
- known workarounds, if any.

## What counts as a vulnerability

`ai-sdlc` is a kit of templates and scripts: it does **not** work with secrets, does not
access the network, and has no remote services. The most sensitive surfaces are:

- `bootstrap.sh` and the `template/tools/*.py` tools — writing to the target repository and
  path bypasses (symlink/hardlink, path traversal, special file types, injection of `{{…}}`
  tokens, JSON/TOML escaping, non-UTF-8 files);
- a false "green" check result (a gate fails to catch a violation it is required to catch);
- a violation of a core invariant (idempotency, read-only).

The boundaries and expected behavior of the tools are described in
[README.md](README.md), [DECISIONS.md](DECISIONS.md), and [template/tools/README.md](template/tools/README.md).

## Our commitments

- We acknowledge receipt of a report within a reasonable time.
- We keep the details private until a fix is released.
- We credit the reporter in the release notes if they wish.

Thank you for responsible disclosure.
