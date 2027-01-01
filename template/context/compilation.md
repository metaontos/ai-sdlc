**English** | [Русский](compilation.ru.md)

# Context compilation — assembling context for a role and scope

The agent works not "on the whole repository" but on an **assembled context**: a minimally sufficient
set of sources for a specific role and scope. Extra context blurs requirements; missing context
breeds guesses.

The contents are copied into the target repository (`{{NEUTRAL_ROOT}}/context/`).

## Principles

- Context is chosen **for the scope**, not "just in case".
- Sources are taken from the hierarchy of truth by priority, without duplication.
- Every statement in the report references a source; no source means it is an assumption, and it is
  marked explicitly.
- Secrets and `.env` never enter the context.

## Set by scope

| scope | Knowledge | Execution | Verification |
|---|---|---|---|
| `trivial` | — | file being modified | playbook lint/build |
| `small` | nearest context of the file | file + tests | playbook test |
| `standard` | SPEC + relevant ADR + locus | affected modules + playbooks | playbook test/lint/typecheck |
| `complex` | the whole spec package + traceability graph + code map | affected modules + worktrees | playbooks + independent review |
| `debug` | spec/contract + logs/reproduction | reproduction + diagnosis | regression test |
| `vague` | locus/README and the problem statement | — | — |
| `onboard` | existing documentation (locus), README | entry points | — |

## Assembly order

1. Determine the scope (triage).
2. Take from the hierarchy of truth **only** the needed layers (see the table).
3. For `standard`/`complex` — assemble `TRACE` from the spec package (do not re-read all the code).
4. For brownfield — add the code map (Graphify, if built), not the entire source.
5. Record the context in one line in the report:

```text
context: scope=<x>, sources=[.archcore/SPEC-12, ADR-3, docs/spec/...], graph=on|off
```

## Anti-patterns

- "I'll read the whole repository" — expensive and blurs requirements.
- Loading `.archcore/` without the package (the whole root instead of a specific spec).
- Mixing locus documentation and `.archcore/` duplicates in one context.
