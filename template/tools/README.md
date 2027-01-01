**English** | [Русский](README.ru.md)

# Tools (read-only)

Copied into the target repository (`{{NEUTRAL_ROOT}}/tools/`). All tools **change nothing** —
they only read documents and git history. The only exception is the explicit
`debt-ratchet.py --write-budget` flag, which atomically creates
`{{NEUTRAL_ROOT}}/debt-budget.json`; without the flag the tool is read-only.

## sdd_audit.py

SDD traceability and metrics audit.

```bash
python3 {{NEUTRAL_ROOT}}/tools/sdd_audit.py --repo . --trace          # orphan-детект и связи
python3 {{NEUTRAL_ROOT}}/tools/sdd_audit.py --repo . --metrics        # статусы, lifecycle, коммиты docs
python3 {{NEUTRAL_ROOT}}/tools/sdd_audit.py --repo . --trace --metrics --json
python3 {{NEUTRAL_ROOT}}/tools/sdd_audit.py --repo . --docs-root .archcore --docs-root docs/spec
```

Default documentation roots: `.archcore`, `docs/spec`, `docs`
(existing ones are taken). Requires `python3` (stdlib).

Explicit `--docs-root` paths must exist and be directories inside the repository.
Repo and roots are normalized to real paths; equivalent symlink aliases of the root
are allowed, documents outside the repo are not. Missing auto-roots are allowed.
Nested symlink directories are forbidden, including internal links and cycles;
if needed, pick their real directory with a separate `--docs-root`.
Subdirectory enumeration errors are not skipped. Document ID/area collisions,
read/UTF-8 errors, and an invalid header yield code `2`
with the path and reason on stderr, with no partial JSON report. A complete report returns `0`.
Markdown inputs must be regular files (an internal symlink to a regular file
is allowed). FIFOs and other special types yield code `2` before reading, without hanging.

Frontmatter: top-level string fields, unquoted values,
JSON-compatible double quotes, and YAML single quotes (`''` inside a string) are supported.
A `#` comment after a value is separated by a space; inside quotes `#` is preserved.
This is not a general-purpose YAML parser: nested metadata is not used in metrics.

The parser reads requirement declarations and explicit `Trace links` / `TRACE` sections,
not illustrative code blocks or arbitrary ID mentions. The ID scope is the document:
`SPEC-12/R-001`; the detailed format is in `traceability.md`. The MCP graph and the existence
of code/tests are not checked directly.
A fence starts with at least three backticks or tildes at an indent of up to three spaces.
Closing requires the same character, no shorter length, and only spaces/tabs after the
delimiter; a line with a non-whitespace suffix stays inside the example. Backticks in the
info string of a backtick-fence are forbidden.
Markdown line boundaries are only CR, LF, and CRLF; VT/FF/NEL and Unicode separators
are not stripped before the suffix check and do not turn an example into a TRACE.

The JSON field `documentation_commits` counts commits of the selected documentation roots.
With an empty roots list it equals `0`; the entire repository history is not queried.
It replaces the former `spec_churn_commits`: it is not the share of changes after `approved`
and not a Spec churn metric. When there are no requirements, `trace_completeness` = `null`.

For interpretation, see `{{NEUTRAL_ROOT}}/spec-package/traceability.md` and
`{{NEUTRAL_ROOT}}/metrics/sdd-metrics.md`. The report is advisory: each
orphan is either closed or explained in the evidence bundle.

## web-legacy-scan.py

Advisory scan for legacy practices in web code (HTML/JS/TS/CSS and SFC components).

```bash
python3 {{NEUTRAL_ROOT}}/tools/web-legacy-scan.py --repo .                      # весь репозиторий
python3 {{NEUTRAL_ROOT}}/tools/web-legacy-scan.py --repo . --path src --path public
python3 {{NEUTRAL_ROOT}}/tools/web-legacy-scan.py --repo . --json
```

The list of legacy signals is hardcoded in the tool itself (`RULES`): outdated DOM/JS APIs,
presentational HTML tags, Application Cache, vendor CSS prefixes, and the like.
Directories with a leading dot and `node_modules`/`dist`/`build`/`coverage`/`vendor` are skipped;
symlinks are not followed — both during tree traversal and for an explicit `--path`
(a symlink path is rejected). Explicit `--path` paths must exist inside the repository.
`.html`/`.htm` files are also scanned for the JS/CSS blocks embedded in them (like SFC components).

The report is **advisory**: findings do not block the build and return code `0`; code `2` is only
an argument/environment error. An unreadable artifact is marked as `inconclusive`
(path + reason) and does not go into `scanned`; the scan continues. For the loop's target Baseline,
see `{{NEUTRAL_ROOT}}/playbooks/web.md`.

## toolkit-drift.py

Read-only drift check of managed content: comparing installed artifacts against the
registry `{{NEUTRAL_ROOT}}/manifest.json`, which was written by `bootstrap.sh`.

```bash
python3 {{NEUTRAL_ROOT}}/tools/toolkit-drift.py --repo .                 # advisory-отчёт
python3 {{NEUTRAL_ROOT}}/tools/toolkit-drift.py --repo . --strict        # код 1 при дрейфе
python3 {{NEUTRAL_ROOT}}/tools/toolkit-drift.py --repo . --json
python3 {{NEUTRAL_ROOT}}/tools/toolkit-drift.py --repo . --manifest {{NEUTRAL_ROOT}}/manifest.json
```

The manifest stores SHA-256 **as of install time**, so the check does not depend on
re-rendering templates: changing `DOC_ROOT`/environment does not produce false drift (unlike
comparing against freshly rendered templates). Two kinds of artifacts are checked:

- `copy` — the file is fully managed by the kit (rules, playbooks, spec package, contracts,
  context, metrics, `hosts`, `tools`, skill): `missing` if the file is absent, `drift` on
  a hash mismatch;
- `managed-block` — the segment between the `ai-sdlc-toolkit:start`/`end` markers of the root
  instructions file (`AGENTS.md` | `CLAUDE.md` | `GEMINI.md`): `missing-block` if the markers are absent,
  `drift` on a mismatch. User edits **outside** the block are not counted as drift.

Additionally (advisory), files in managed directories that are not in the
manifest (`untracked`) are reported; they do not affect the exit code. The manifest
itself is not included in its own list. If the repository has several manifests (several hosts),
auto-detection is ambiguous — specify the desired one via `--manifest`.

Exit codes: `0` — report (including on drift), `1` — only with `--strict` and
detected drift/missing, `2` — argument/environment error (e.g., the manifest is not
found). The comparison normalizes line endings (CRLF → LF), so the hash is
platform-independent.

## debt-ratchet.py

Structural debt ratchet: a debt counter against a stored budget (`--strict` is the CI gate).

```bash
python3 {{NEUTRAL_ROOT}}/tools/debt-ratchet.py --repo .                    # advisory-отчёт
python3 {{NEUTRAL_ROOT}}/tools/debt-ratchet.py --repo . --strict           # код 1 при росте
python3 {{NEUTRAL_ROOT}}/tools/debt-ratchet.py --repo . --json
python3 {{NEUTRAL_ROOT}}/tools/debt-ratchet.py --repo . --max-lines 500
python3 {{NEUTRAL_ROOT}}/tools/debt-ratchet.py --repo . --write-budget     # защёлкнуть (вниз)
```

The single "debt" is the sum of two aggregates: `oversized-file` (the number of sources longer
than the line threshold) and `debt-marker` (the number of `TODO`/`FIXME`/`HACK`/`XXX` markers).
Only sources are counted (`SOURCE_SUFFIXES`); documents and configs are not included in the debt.
Directories with a leading dot and `node_modules`/`dist`/`build`/`coverage`/`vendor`/`target`/`venv` are
skipped; symlinks are not followed; an unreadable artifact is marked as `inconclusive`, and the scan continues.

The budget is stored in `{{NEUTRAL_ROOT}}/debt-budget.json` (this is repository state, not a
managed kit artifact, so it is outside `manifest.json`). The tool is **read-only by
default**. The `--write-budget` flag atomically writes the budget and takes, per rule,
`min(stored, current)`, so the level can **only decrease** — raising it above the
already accepted one is impossible by construction; the write refuses if the target is a symlink/hardlink.

Exit codes: `0` — report (including growth without `--strict` and a missing budget; in that case the
gate is inactive), `1` — only with `--strict` and debt growth above the budget, `2` — argument/environment
error. The `max_lines` threshold is stored in the budget; a mismatch with the current
`--max-lines` is flagged (`threshold_mismatch`), since comparing against a different threshold
is incorrect.

## docs-lint.py

Read-only lint of canonical documentation: links and template tokens.

```bash
python3 {{NEUTRAL_ROOT}}/tools/docs-lint.py --repo .                     # advisory-отчёт
python3 {{NEUTRAL_ROOT}}/tools/docs-lint.py --repo . --strict            # код 1 при находках
python3 {{NEUTRAL_ROOT}}/tools/docs-lint.py --repo . --json
python3 {{NEUTRAL_ROOT}}/tools/docs-lint.py --repo . --path .archcore --path docs/spec
```

By default, Markdown files of the neutral root (`{{NEUTRAL_ROOT}}`) are linted; explicit
`--path` (inside the repository) sets a different set of roots. Directories with a leading
dot and `node_modules`/`dist`/`build`/`coverage`/`vendor`/`target`/`venv` are skipped; symlinks are not
followed.

Two classes of defects are checked:

- `broken-link` — a local link that does not resolve to an existing file or directory
  inside the repository. Inline links `[…](target)` are parsed (the target may be in `<…>` and
  contain spaces) as well as reference-style definitions `[метка]: target`. External URLs,
  `mailto:`/`tel:`/`data:` and pure anchors `#…` are skipped; the `#` fragment and query are stripped;
  inline-code spans (text in backticks) and code blocks are not scanned for links.
  A code-block fence is closed only by the same character (`` ` `` or `~`) and a length no
  shorter than the opening one;
- `token-*` — a template token `{{ИМЯ}}`. `unrendered-token` — a known token name was left
  unrendered (installed content must be rendered); `unknown-token` — the name
  is not in the `bootstrap.sh` token contract; `malformed-token` — a lone `{{` without a closing.
  Inline-code spans are excluded here too; tokens inside fence blocks are checked.

The report is **advisory**: code `0` always, `1` — only with `--strict` and findings (for the CI gate),
`2` — argument/environment error. An unreadable artifact is marked as `inconclusive`,
and the lint continues.

## review-risk.py

Read-only risk classification of a changeset — helps choose the review route before merge.

```bash
python3 {{NEUTRAL_ROOT}}/tools/review-risk.py --repo .                     # advisory-отчёт
python3 {{NEUTRAL_ROOT}}/tools/review-risk.py --repo . --strict            # код 1 при пороге
python3 {{NEUTRAL_ROOT}}/tools/review-risk.py --repo . --json
python3 {{NEUTRAL_ROOT}}/tools/review-risk.py --repo . --base origin/main --fail-on high
python3 {{NEUTRAL_ROOT}}/tools/review-risk.py --repo . --path src/api/router.py
```

Changed files are laid out across the `low`/`medium`/`high`/`critical` levels of the
"impact · scope · recovery · uncertainty · authority" taxonomy. A file's level is the
**maximum** over the triggered signals, the changeset's level is the maximum over files; **diff size
does not determine risk** (a broad documentation edit stays `low`).

The signals are hardcoded lists (`PATH_RULES`, `CONTENT_RULES`) in the tool itself. By path:
migrations/DDL and secret material — `critical`; authentication/authorization, public API,
infrastructure/CI, the governance loop — `high`; dependencies, configs, concurrency —
`medium`; tests, documentation, assets — `low`. By **added lines** of the diff: a hardcoded
secret and destructive SQL — `critical`, check suppression (`# noqa`, `eslint-disable`,
`@ts-ignore`, `pytest.mark.skip`…) — `medium`. A file without signals is classified
conservatively as `medium` (a recognized source or an unknown type) — the absence of a signal
does not mean `low`.

The changeset is taken from git: `git diff --name-status -M <BASE>` (`BASE` defaults to
`HEAD` — uncommitted and already-committed-over-BASE edits). On rename/copy the new path
is taken; for a deleted file the content rules do not apply. Alternatively, `--path`
(may be several) reads the file in full and overrides git. Edits without added lines
(e.g., binary) are marked `inconclusive`.

The report is **advisory**: code `0` always (including on risk without `--strict`), `1` — only with
`--strict` and reaching the `--fail-on` threshold (default `high`), `2` — argument/environment
error (no git, unknown ref, path outside the repository/missing).

## skill-index.py

Read-only index of the repository's skills with advisory recommendations (inventory).

```bash
python3 {{NEUTRAL_ROOT}}/tools/skill-index.py --repo .                    # advisory-отчёт
python3 {{NEUTRAL_ROOT}}/tools/skill-index.py --repo . --strict           # код 1 при не-KEEP
python3 {{NEUTRAL_ROOT}}/tools/skill-index.py --repo . --json
python3 {{NEUTRAL_ROOT}}/tools/skill-index.py --repo . --path .trae/skills
```

A skill is a directory with a `SKILL.md` file; the index is derived from the filesystem. For each
skill facts are collected (name/description from frontmatter, version, license, an external-provenance
flag by the `source`/`origin`/`upstream` keys, size, file count, hash) and a
hardcoded list of `RULES` is applied: `missing-frontmatter`, `missing-description`,
`oversized`, `unlicensed-external` → `REVIEW`; `duplicate-name`, `duplicate-content` →
`MERGE_CANDIDATE`; `stub` → `REMOVE_CANDIDATE`. A skill's level is the **maximum** over the triggered
rules; duplicates flag all participants. A recommendation is a suggestion, not an action:
the tool renames and deletes nothing.

Service and build directories are skipped (`.git`, `.sdlc-backup-A`, `node_modules`/
`dist`/`build`/`coverage`/`vendor`/`target`/`venv`); host skill directories (hidden,
of the `.trae/skills` kind) are traversed. Symlinks are not followed: both a symlink `SKILL.md` and
a symlink directory are marked `inconclusive`. The auto-root is the entire repository; explicit `--path`
paths must exist and be directories inside the repository.

Exit codes: `0` — report (including on recommendations without `--strict` and when there are
no skills), `1` — only with `--strict` and at least one non-`KEEP` recommendation, `2` —
argument/environment error.

## context-pack.py

Read-only **single-call** context assembly for a scope (following ADR-012).

```bash
python3 {{NEUTRAL_ROOT}}/tools/context-pack.py --repo . --scope standard \
    --knowledge .archcore/SPEC-12/SPEC.md --execution src/api/router.py \
    --verification tests/test_router.py
python3 {{NEUTRAL_ROOT}}/tools/context-pack.py --repo . --scope debug \
    --knowledge spec/DEBUG.md --execution logs/repro.txt \
    --verification tests/test_regression.py --graph --json
```

Sources are specified **explicitly** and laid out across the `knowledge` → `execution` →
`verification` planes (fixed order; within a plane, by path). The scope's planes
(`trivial`/`small`/`standard`/`complex`/`debug`/`vague`/`onboard`) are defined by the
`context/compilation.md` table: a plane outside the scope is rejected (`PLANE_NOT_IN_SCOPE`), and
the absence of a mandatory plane is `CONTEXT_INCOMPLETE`. The single block is delimited by
`<!-- ai-sdlc-context:begin/end -->` markers, each source by `source`/`source-end` markers; at the
end a fixation line `context: scope=…, sources=[…], graph=on|off` is printed
(`--graph` marks the assembled Graphify code map — `graph=on`, see `compilation.md`).

The context goes into the agent's prompt, so security policies apply (as with the
other kit tools): a secret-material path (`.env`, `id_rsa`, `credentials`,
`*.pem`/`*.key` — the `secret-material` pattern from `review-risk.py`) is rejected
(`SECRET_SOURCE`); a symlink source (or a symlink path component) is not followed
(`SOURCE_SYMLINK`); content with the kit's own context markers (the substring
`ai-sdlc-context:`) is rejected — otherwise the block boundaries are ambiguous (`SOURCE_HAS_MARKERS`).

The limit of the assembled text is `--limit` (default `262144` bytes); exceeding it is the
`CONTEXT_TOO_LARGE` rejection, and the text is **never** truncated. The tool writes nothing: stdout is
the single block (in JSON mode, an envelope with the `ai-sdlc.context-pack.v1` schema).

Exit codes (following ADR-012, distinct from the other kit tools): `0` — assembled;
`1` — `INTERNAL_ERROR`; `2` — argument/environment rejection (`INVALID_ARGUMENT`,
`UNKNOWN_SCOPE`, `PLANE_NOT_IN_SCOPE`, `DUPLICATE_SOURCE`, `PATH_ESCAPE`, `SECRET_SOURCE`,
`CONTEXT_TOO_LARGE`, `ROOT_NOT_FOUND`); `3` — source/path not resolved
(`SOURCE_NOT_RESOLVED`, `SOURCE_UNREADABLE`, `SOURCE_SYMLINK`, `SOURCE_HAS_MARKERS`); `4` —
invalid scope state (`CONTEXT_INCOMPLETE`). On any non-zero code, stdout is empty.

## From the kit

From the kit root:

```bash
make audit REPO=/abs/path/to/repo
make drift REPO=/abs/path/to/repo
make debt REPO=/abs/path/to/repo
make docs-lint REPO=/abs/path/to/repo
make risk REPO=/abs/path/to/repo
make skills REPO=/abs/path/to/repo
make context REPO=/abs/path/to/repo SCOPE=standard ARGS="--execution src/x.py"
```
