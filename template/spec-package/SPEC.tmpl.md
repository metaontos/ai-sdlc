---
title: <specification title>
status: draft            # draft | accepted | rejected — the coarse Archcore scale (preserved by MCP)
---

# Meta

<!-- Archcore create_document/update_document preserves only `title`
     and `status` from the YAML header; we keep the other fields here, in the document body, so they are not lost. -->

id: SPEC-<NNN>
lifecycle: draft         # draft | review | approved | implemented | verified | superseded | rejected
owner: <role/person>
created: <YYYY-MM-DD>
locus: {{DOC_ROOT}}

# Problem

<What problem we solve and for whom. One or two sentences without a solution.>

# Intended outcomes

- <observable outcome 1>
- <observable outcome 2>

# Stakeholders

- <who depends on the decision>

# Scope

- <what is in scope>

# Non-goals

- <what is deliberately out of scope>

# Glossary

- **<term>** — <definition without synonyms>.

# Assumptions and unknowns

- Assumption: <...>
- Open question: <...>

# Functional requirements

Each clause is normative (modal verb: MUST/SHOULD/MAY), verifiable, and has an ID.

## R-001

The system MUST <...>.

## R-002

The system MUST <...>.

# Quality attributes

## Q-001

<Performance / reliability / security / availability — measurable.>

# Business rules

- BR-001: <...>

# Scenarios

```gherkin
Given <контекст>
When <действие>
Then <наблюдаемый результат>
```

# Contracts

- Inputs: <types, ranges, units, states>.
- Outputs: <types, ranges, units, states>.
- Errors/boundaries: <...>.

# Architecture impact

- Affected components: <...>
- Decisions made: ADR-<NNN>

# Security and privacy

- Secrets/keys: <how they do not enter the repository/logs>.
- PII/privacy: <which data, basis, retention period>.
- Dependency licenses: <...>
- See security-checklist.md.

# Data and migration

- Data model: <...>
- Migrations and backward compatibility: <...>

# Observability

- Metrics/logs/traces by which the execution of the outcomes is visible: <...>

# Acceptance criteria

- AC-001 ← R-001: <how we check>
- AC-002 ← R-002: <how we check>

# Verification plan

- Tests: <unit/integration/e2e, where they live>
- Manual checks: <...>
- Commands: see {{NEUTRAL_ROOT}}/playbooks/

# Rollback

- How to roll back the change and by which signal.

# Trace links

- R-001 satisfies SPEC-<NNN>
- <module/symbol> implements R-001
- <test/symbol> verifies R-001
- ADR-<NNN> refines R-001
- SPEC-<NNN> supersedes SPEC-<MMM>

> The format and vocabulary of relations — in traceability.md. Relations are duplicated in the Archcore graph
> (`add_relation`), where supported. Fill in the IDs and symbols; remove inapplicable relations.
