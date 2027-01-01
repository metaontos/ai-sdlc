**English** | [Русский](CONTRIBUTING.ru.md)

# How to contribute to ai-sdlc

Thank you for your interest in the project. `ai-sdlc` is a portable AI-SDLC adoption kit:
process templates, host rules, a specification package, gates, and read-only tools. We
welcome issues, discussions, and pull requests.

By participating in the project, you agree to the [Code of Conduct](CODE_OF_CONDUCT.md).

## Getting started

1. Read [README.md](README.md) — what this kit is and what it consists of.
2. Complete the course module
   [docs/course/05-contribute](docs/course/05-contribute/README.md) — how to change the kit safely.
3. Take a look at [METHODOLOGY.md](METHODOLOGY.md) §9, §13 and [DECISIONS.md](DECISIONS.md) —
   the boundaries of the core and the accepted decisions (`D-kN`).

## Environment

- `python3` (stdlib; no third-party dependencies);
- `bash`, `git`, POSIX utilities (`grep`, `mktemp`);
- optionally `shellcheck` (for `make lint`);
- optionally the `archcore` CLI in `PATH` (for `make verify`).

## Local check before a PR

From the repository root:

```bash
make test     # regression tests (stdlib, temporary repositories) — mandatory
make lint      # shellcheck bootstrap.sh (if installed)
make verify    # installer idempotency (requires the archcore CLI in PATH)
```

`make test` must be green. If you changed `bootstrap.sh`, run `make lint`
and, if `archcore` is available, `make verify`.

## How to propose a change

1. Fork the repository and create a branch from `main`:
   `git switch -c fix/kit-short-topic` or `feat/kit-short-topic`.
2. Make your edit according to the rules below.
3. Run the checks and make sure `git status` contains no extra files.
4. Open a pull request using the template; describe **why** the change is needed, not just **what**.
5. Wait for green CI and a maintainer review.

Direct push to `main` is forbidden — changes go only through PRs.

## Rules for changing the core

- **`template/` is the sole owner of the process templates.** Edit `template/`, not the
  target repository: the next run of `bootstrap.sh` will overwrite the edit in the target repo.
- **Host-neutral tokens.** In rules and the managed block, use `{{NEUTRAL_ROOT}}`,
  `{{RULES_DIR}}`, `{{SKILLS_DIR}}`, `{{MAIN_RULE}}`, `{{AGENTS_FILE}}`, `{{DOC_ROOT}}`, `{{PROJECT_NAME}}`, `{{REPO_PATH}}`,
  `{{ARCHCORE_BIN}}`, `{{BASELINE_TARGET}}`, `{{HOST}}`, `{{HOST_STATUS}}`. There must be no
  host-specific paths in the core — the layout is defined by the adapter `template/hosts/<NAME>/`.
- **Code is in Russian** (comments, messages), **identifiers and paths are in English**.
- **Style** — same as in the existing code: POSIX compatibility, stdlib, read-only tools,
  no forward-compat stubs "for the future".
- **Documentation.** A core decision → [DECISIONS.md](DECISIONS.md) (`D-kN`); a change to
  the composition/behavior → [CHANGELOG.md](CHANGELOG.md) (Keep a Changelog / SemVer).
  If you added/renamed an artifact, sync the "Contents" section in [README.md](README.md) and,
  when the mandatory set changes, `required_groups` in `bootstrap.sh`.
- **Idempotency is a core invariant.** A repeated run of `bootstrap.sh` without source
  changes does not change the tree of the target repository. Do not break it (a single JSON
  format for `merge-json`, deterministic writes, preservation of line endings).

## Documentation languages

For bilingual documentation, `NAME.md` is the English default and `NAME.ru.md` is
its Russian counterpart. Update both in the same PR. Keep the language switcher
at the top of each page and link to the same language when a counterpart exists.
Do not translate executable commands, flags, template tokens, or requirement IDs.

The files shipped from `template/` follow the same convention: `bootstrap.sh`
installs the English `NAME.md`, and the Russian source travels with the kit as
`NAME.ru.md`. When the Russian twin is installed next to the English page, the
English page carries the switcher; a Russian twin that must not be installed (for
example `SPEC.tmpl.md` or a profile rule) lives under a non-copied `_ru/`
subdirectory. Installer output stays in Russian.

## What we do not accept

- Edits to target repositories instead of `template/`.
- New network/server dependencies (a violation of zero-dependency and host-agnostic).
- Embedding external layers (memory, design skills) into `bootstrap.sh` — they are described
  as external optional layers (see `D-k44`, `D-k45`).
- Secrets, real machine paths, and personal data in files and tests.

## Commit and PR style

- Format (Conventional Commits): `type(kit): short description`.
  Types: `feat`, `fix`, `docs`, `chore`, `test`, `refactor`.
  Example: `fix(kit): закрыть дрейф manifest при втором хосте`.
- One PR — one logical edit. Do not mix refactoring and behavior.

## Templates

- [Issue](https://github.com/metaontos/ai-sdlc/issues/new/choose) — bug report and
  feature request templates.
- [PR form](.github/PULL_REQUEST_TEMPLATE.md) — readiness checklist.
- Questions and ideas — in
  [Discussions](https://github.com/metaontos/ai-sdlc/discussions) or an issue.

## Contribution license

By submitting a PR, you agree that your contribution is distributed under the project
license — [MIT](LICENSE).
