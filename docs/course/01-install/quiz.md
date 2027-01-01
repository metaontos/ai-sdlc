**English** | [Русский](quiz.ru.md)

# Quiz 01: Install the harness

Answer the eight questions before reading the Answers section.

Topics: `bootstrap.sh` flags, fail-first preflight, backups and idempotency, the host
layer (`host.conf`, the registry, and tokens), and the installation sequence in
[ONBOARDING.md](../../../ONBOARDING.md).

## Questions

1. Which `bootstrap.sh` flag is required, and what happens if you omit it?

2. What does `--dry-run` do? Does it change the target repository's Git status?

3. Where is state A saved? Which flag skips the backup? What entry goes into `.gitignore`?

4. How does bootstrap determine `DOC_ROOT` if `--doc-root` is not set?

5. Name four things that bootstrap does not do.

6. Which `host.conf` field controls how the MCP server is declared, and what values
   does it accept? Which field sets the host status?

7. What does `template/hosts/hosts.conf` contain, and which host is the reference?

8. Put the onboarding steps in order. Which one creates `.archcore/`?

## Answers

1. **`--repo PATH`** takes the absolute path to the target Git repository. Without it,
   the script exits immediately, reports `--repo обязателен` (`--repo is required`),
   and prints usage information.

2. **`--dry-run`** prints the plan as a list of files prefixed with `[dry-run]` and
   **writes nothing**. The target repository's Git status does not change.

3. State A is saved in **`.sdlc-backup-A/`**. Use **`--no-backup`** to skip it.
   Bootstrap creates the original backup once and does not overwrite it on subsequent
   runs. It adds **`.sdlc-backup-*/`** to `.gitignore`.

4. Bootstrap picks the **first existing directory** from the host adapter's
   `HOST_DOC_ROOT_CANDIDATES` (by default, `docs/spec` before `docs`). If none exists,
   it uses the profile's `DOC_ROOT_DEFAULT` when set, or leaves the value empty.

5. Any four: it does not create `.archcore/`; commit, push, merge, open a PR, or deploy;
   install CI without `--with-ci`; configure branch protection; modify user skills,
   specs, or documents (it updates its own toolkit-managed `egm-review/SKILL.md`);
   or read or write secrets.

6. **`HOST_MCP_MODE`** accepts `merge-json`, `write-file`, `merge-toml`, or `none`.
   **`HOST_STATUS`** is either `reference` or `verify`. For `merge-json`,
   `HOST_MCP_JSON_KEY` specifies the server container (`mcpServers` or `mcp`).

7. `hosts.conf` lists the available hosts:
   **`HOSTS="trae codex opencode pi claude gemini generic"`**.
   **`trae`** is the `reference` host; the others are marked `verify`.

8. The order is **preflight → recon → params → dry-run → apply → archcore init → verify**.
   **`archcore init`** creates `.archcore/`; bootstrap does not.

## How to check your answers

- Look up flags and fields in the [bootstrap.sh](../../../bootstrap.sh) header or
  [template/hosts/README.md](../../../template/hosts/README.md).
- Check what bootstrap does and does not do in [README.md](../../../README.md) and
  [CHECKLIST.md](../../../CHECKLIST.md).
- Run [the lab](lab.md) to verify the answers in practice.
