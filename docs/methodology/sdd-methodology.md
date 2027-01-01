**English** | [Русский](sdd-methodology.ru.md)

# Spec-Driven Development: An Agent-Agnostic Methodology for AI-Driven Development

> **Document status.** This is a working methodology, not a draft overview. It describes
> Spec-Driven Development as an engineering discipline and uses the portable
> [`ai-sdlc`](../../README.md) kit as its **reference implementation**. The methodology is
> deliberately **agent-agnostic**: it defines a contract that each host implements with
> its own tools, whether that host is TRAE, Codex, opencode, Claude Code, Gemini, or another.

## Abstract

Spec-Driven Development (SDD) makes the specification the primary artifact throughout the
development lifecycle. It connects intent, requirements, architecture decisions, implementation
plans, tests, code, operational checks, and the system's later evolution. This matters even more
in AI-native development: a language model can produce large volumes of code quickly, but it
does not independently understand goals, constraints, or acceptable trade-offs. The main
engineering challenge is therefore managing interpretation, context, evidence of conformance, and
change, rather than generating code.

This document defines SDD and introduces a layered specification model, a typed traceability
graph, the lifecycle, quality gates, agent roles and permissions, verification workflows, metrics,
and maturity levels. It also describes the **agent-agnostic architecture** and the
**`ai-sdlc` reference implementation**: persistent rules, pre-code specification review by
isolated subagents, document authoring through a canonical source of truth, CI gates, and
portable profiles.

**Key words:** Spec-Driven Development, SDD, AI-SDLC, agent-agnostic, requirements engineering,
traceability, quality gates, evidence bundle, architecture decision records, LLM, subagents.

---

## 1. Purpose and context

### 1.1. Audience and purpose

This document is for engineering teams and individual developers who use coding agents and want
predictable, verifiable results and a record of why decisions were made. It also serves as the
specification for `ai-sdlc`: each section maps to artifacts in the reference implementation (§14).

### 1.2. Reference implementation

The methodology is testable. Its core is implemented in `ai-sdlc`, a portable set of templates
and an installation script that can be applied idempotently to any Git repository. The kit is
an **implementation example**, not the only way to use SDD. Any agent host that implements the
contract in §4.2 can use the same methodology.

### 1.3. Terminology

- **Host (agent host)** - agent execution environment: IDE agent, CLI agent or orchestrator that
  provides instructions, procedures, tools, subagents and hooks.
- **Harness** means the process rules and configuration applied to a repository.
- **Kit** - portable repository with templates and harness installation script.
- **Locus** is the canonical documentation of a specific project (`DOC_ROOT`).
- **Spec package** is a versionable set of interrelated normative artifacts, rather than a single
  file (§5.3).

---

## 2. The problem of controlled generation

### 2.1. From scarce code to scarce certainty

Traditional software engineering was built around expensive implementations: design made it less
likely to waste effort on the wrong system. Generative AI reduces the cost of the first
implementation, but does not eliminate the cost of error; Moreover, cheap generation allows the
rapid accumulation of locally plausible and globally incompatible solutions.

Ambiguity of requirements steadily reduces the quality of LLM code generation: models create
functionally divergent implementations of one unclear requirement and do not always recognize the
source of ambiguity [1][2]. Therefore, AI-assisted development does not cancel engineering
certainty, but increases its value.

### 2.2. Code as a hypothesis

The agent code should not be treated as a ready-made solution, but as a **testable hypothesis**
about the implementation of the specification. The hypothesis undergoes independent tests: semantic
(whether the behavior is desired), contractual (whether interfaces and invariants are preserved),
architectural (boundaries and dependencies), empirical (tests and operation), normative (security,
privacy, compliance) and evolutionary (whether mutability is degraded). Studies document syntax
errors, invalid references, and conflicts with real APIs; rich context improves the result, but
does not eliminate the need to check [3][4]. Therefore, the AI-SDLC architecture optimizes not the
amount of generation, but the speed of obtaining **verified compliance**.

### 2.3. What SDD keeps in agreement

The main object of SDD is not the specification text, but the **matching relation**:

```text
C = <I, S, A, P, K, T, O, E>
```

where `I` is intent and value; `S` - system of requirements and restrictions; `A` - architecture
and solutions; `P` - transformation plan; `K` - code and configuration; `T` - tests and checks; `O`
- observed operational behavior; `E` - proof of compliance.

Development is manageable if explicit relationships are maintained between elements, and a change
to any significant element triggers an analysis of the affected relationships.

---

## 3. Definition of Spec-Driven Development

### 3.1. Working definition

> **Spec-Driven Development is a method for the development and evolution of software systems in
> which a verifiable, versioned and traceable specification drives the transitions from intent to
> architecture, plan, implementation, verification and operation, and changes are allowed through
> explicitly defined contracts and quality gates.**

### 3.2. Six signs

1. **Verifiability.** Assertions are translated into acceptance criteria, tests, invariants,
   analyzers, or manual procedures.
2. **Versionability.** A specification change is an observable engineering event.
3. **Traceability** Establishes the origin of the requirement and its associated solutions, code,
   and evidence.
4. **Managing role.** The specification constrains the implementation rather than retrospectively
   describing it.
5. **Cyclicity.** A detected discrepancy returns the process to the desired level, and is not
   masked by editing the test.
6. **Proportionality.** The rigor of the process depends on the risk and irreversibility of the
   change.

### 3.3. What SDD is not

SDD is not identical: waterfall (the specification is developed iteratively); “documentation before
code” (documentation may be inaccurate and unverifiable); prompt engineering (specification is more
durable than dialogue); automatic code generation (implementation is just one transition); formal
methods (several degrees of formality are allowed); BDD/TDD (they cover only part of the executable
contracts); architecture (the specification covers both problem space and solution space);
bureaucracy (the process is scaled by risk).

### 3.4. Three modes

| Mode | Main object | Typical remedies | Region |
| --- | --- | --- | --- |
| Documentary | requirements, criteria, ADR, plans | Markdown, review, tracker | most product changes |
| Executable | examples, contracts, diagrams, properties | BDD, contract tests, JSON Schema, OpenAPI, property-based | API, integrations, business rules |
| Formal | invariants and transition systems | TLA+, Alloy, model checking | distributed, safety-, mission-critical |

A mature organization combines modes. A mistake is both informal text for a critical protocol and
an expensive formalization of a low-risk change.

---

## 4. agent-agnostic architecture

### 4.1. Five planes

The target architecture separates the planes so as not to concentrate all powers in one agent:

1. **Knowledge plane** - specifications, ADR, policies, models, dictionary (canonical source of
   truth).
2. **Orchestration plane** - workflow, states, gates, role routing.
3. **Execution plane** — agents, code generation, terminal, worktrees.
4. **Verification plane** - tests, analyzers, reviewers, evaluators.
5. **Delivery plane** - Git, CI/CD, registry of artifacts, environments, observability.

An agent that can simultaneously change requirements, code, tests and production does not check its
own work, but only confirms its own interpretation.

### 4.2. Agent Host Model

To make the methodology portable, an abstract **host contract** is introduced. Any host that
implements these capabilities supports SDD. File and command names are secondary.

| Opportunity | Assignment to SDD | Mandatory |
| --- | --- | --- |
| Standing instructions | language, hierarchy of sources of truth, boundaries of authority, prohibitions | required |
| Reused procedures | specification, design, plan, implementation, review, release | required |
| Tools (MCP/tool) | access to canonical documents and code structure | required |
| Isolated subagents | independent review with zero context (group) | needed for design gate |
| Hooks/automation | forcing invariants outside the prompt | optional |
| External CI/CD | strict checks, branch protection, approvals | required |

**Principle:** the contract is portable, the host is an adapter. The methodology describes *what*
is required, not *what file* expresses it.

### 4.3. Agent matching table

The cells are provided as a guide; for non-TRAE hosts, specific mechanisms are **checked with the
host documentation** before implementation (marked “check”).

| Opportunity | TRAE (reference) | Codex | opencode | pi agent |
| --- | --- | --- | --- | --- |
| Standing instructions | `.trae/rules/*.md` (`alwaysApply` / `globs`) | `AGENTS.md` + host config (check) | `AGENTS.md` + `opencode.json` (check) | `AGENTS.md` (check) |
| Procedures (skills/commands) | `.trae/skills/<name>/SKILL.md`, slash commands | custom prompts (check) | `.opencode/command/` (check) | check |
| Tools/MCP | `.trae/mcp.json` (server `archcore`) | host MCP config (check) | MCP section in the config (check) | check |
| Isolated subagents | subagent launch tool (Task) | check | agents/subagents in the config (check) | check |
| Hooks | Phase 3 (plan) | check | plugins (check) | check |
| CI/CD | GitHub Actions / branch protection | GitHub Actions | GitHub Actions | GitHub Actions |

Practical conclusion: **harness core is portable** - canonical source of truth through MCP,
persistent rules, pre-code review group and CI-gate. The only difference is the way in which rules,
procedures, and tool connection points are declared.

### 4.4. The source of truth as a plane of knowledge

The knowledge plane must have a **repository-backed** canonical source. Markdown is human and LLM
friendly; structured frontmatter - tools; graph - connections; executable schemes - auto-check.
These forms do not compete: they are projections of one engineering knowledge. Recommended
structure (names are secondary; version control, reviewability, typed connections and an
unambiguous status lifecycle are essential):

```text
project/
├── AGENTS.md                  # repository engineering rules
├── <DOC_ROOT>/                # existing canonical documentation (locus)
├── .archcore/                 # canonical specs, ADRs, rules, and plans (through MCP)
├── contracts/                 # schemas, contracts, and policies
├── src/
└── tests/
```

---

## 5. Knowledge: normativity and layers

### 5.1. Hierarchy of sources of truth

Before changing the code, the agent studies in order:

1. `.archcore/` - canonical specifications, ADR, rules and plans for **new** changes (read and
   write - only through MCP tools).
2. Locus (`DOC_ROOT`) - existing canonical project documentation; **do not duplicate** requirements
   between `.archcore/` and her.
3. `AGENTS.md` (root and local) - repository engineering rules.
4. `README.md` - launch and test commands.
5. Existing tests and public contracts.
6. Code structure map (Graphify MCP/CLI), if compiled.

If documents contradict the code, the contradiction **is not resolved silently**: it is described
and submitted to the user for decision.

### 5.2. Hierarchy of normativity

1. legislative, contractual and safety restrictions;
2. project constitution and organizational policies;
3. approved requirements and invariants;
4. accepted ADR and public contracts;
5. change plan;
6. tests and inspections;
7. implementation;
8. explanatory documentation.

If the code contradicts the approved specification, the code is suspected by default. If reality
shows that the specification is wrong, the specification is changed first through a solution, then
the implementation. This prevents the hidden legitimation of random behavior.

### 5.3. Canonical spec package

The minimum spec package contains: identifier and **state**; problem and expected value;
stakeholders; dictionary; functional requirements; quality attributes and restrictions; scenarios
and acceptance criteria; non-goals; assumptions and open questions; architectural implications;
inspection plan; rollback; trace links. The template is in Appendix A.

States: `draft → review → approved → implemented → verified → superseded` (+ `rejected`). A new
entry is created as `draft`; transition to `approved` - only after explicit confirmation by the
user. The instrument can operate with a coarse scale (`draft`/`accepted`/`rejected`); the exact
step is recorded by the `lifecycle:` field in the `# Meta` section of the document body (see
`template/spec-package/SPEC.tmpl.md`) and in the traceability column (§6).

### 5.4. Multilayer model

| Layer | Purpose | Artifacts |
| --- | --- | --- |
| Intent | whose problem, why, what is valuable, what happens if there is no action | problem statement, outcome, stakeholders, business rules, non-goals |
| Behavior | observable behavior without premature implementation | use cases, journeys, events/reactions, pre/postconditions, acceptance criteria, negative scenarios |
| Quality | verifiable quality attributes | scenarios with source, stimulus, environment, artifact, reaction, measure |
| Contracts | machine readable boundaries | OpenAPI/AsyncAPI/GraphQL, JSON Schema, Protobuf, DB constraints, events, state machines, authz, versioning |
| Architecture | solution space limitation | views, boundaries, data ownership, dependencies/prohibitions, topology, threat model, ADR, fitness functions |
| Verification | verification method for each statement | see §9 |

The formulation “the system must be fast” is unsuitable: the quality attribute scenario must
specify a measurable measure. Research documents a gap between theoretical quality models and
actual documentation, especially for NFR [20]; therefore, SDD prohibits “implicit NFRs.”

### 5.5. Contract layer as a generation limiter

The contract does not describe the entire system, but it sharply reduces the space of permissible
interpretations. For an AI agent, a schema is not a reference, but a syntactic and semantic
generation limiter.

---

## 6. Traceability

### 6.1. Typed graph

Let `G = (V, E, τV, τE)` be a graph of engineering artifacts: goals, requirements, solutions,
components, tasks, commits, tests, operational signals. The trace relationship alone is not enough:
we need semantically distinct relationships that explain the origin and consequences of [10]
decisions.

A useful dictionary of link types (the canonical set of `traceability.md`, the same one that
`tools/sdd_audit.py` reads):

- `satisfies` - satisfies (requirement → goal/constraint);
- `refines` — clarifies;
- `implements` - implements;
- `verifies` - checks;
- `derives-from` - removed from;
- `depends-on` - depends;
- `mitigates` - removes risk;
- `supersedes` - replaces.

In the file `TRACE`, both spellings of the name are allowed: the canonical hyphen (`depends-on`)
and the archcore underscore (`depends_on`); the auditor normalizes them to one type. The prefix
`rel:` (`R-004 rel:derives-from R-001`) is equivalent to an entry without a prefix.

### 6.2. Correspondence matrix

Traceability matrix is a convenient graph projection and is **generated** from connections rather
than manually maintained as a second source of truth:

| Requirement | Design/ADR | Code | Test | Production evidence | Status |
| --- | --- | --- | --- | --- | --- |
| R-01 | ADR-012 | `auth/service.py` | `test_lockout` | metric `auth_lockout_total` | Verified |
| Q-03 | ADR-015 | cache config | load test LT-2 | p95 dashboard | Conditional |

### 6.3. Orphan connections and impact analysis

Traceability is valuable as a mechanism for impact analysis, auditing and trust. Systematic reviews
link its problems to accuracy, effort, support and validity [17][18][19]. It is useful to calculate
the blast radius of change: the risk depends not only on LOC, but on semantic relatedness (`BR(c) =
Σ w_type(v)·w_criticality(v)·d(c,v)⁻¹` over reachable artifacts). Orphan code changes, orphan tests
and broken links are tracked.

---

## 7. SDD Life Cycle

### 7.1. Intake

The process begins by classifying the change: type (feature, bug, refactoring, migration, incident,
compliance), scale (trivial, small, standard, complex), risk (reversibility, blast radius, data
sensitivity, criticality), contracts affected, and formality required. Right-sized governance
prevents two extremes: ceremony for each line and uncontrolled generation for systemically
significant changes.

### 7.2. Discovery

Discovery turns a query into a problem for engineering analysis. AI helps formulate questions,
group interviews, look for contradictions, build a dictionary, but **does not invent** stakeholder
intent. Unestablished facts are labeled as hypotheses. Result: problem statement, outcomes, scope,
non-goals, restrictions, list of unknowns. Gate requires that significant unknowns be resolved or
given an owner and a verification plan.

### 7.3. Specification

Functional requirements, quality attributes, business rules, scenarios, acceptance criteria and
trace IDs are formed. A useful atomic requirement pattern:

> Under [condition/event], the system [obligatory response] for [actor/object], respecting
> [constraint], which is verified by [method].

Readiness criteria spec: terms defined; requirements are atomic and verifiable; happy path is
supplemented with errors and boundaries; NFRs are measurable; non-goals exclude obvious extensions;
assumptions are noted; Each critical requirement is assigned a verification method.

### 7.4. Architecture and design

Design begins with an impact analysis of the existing system: affected components, data, contracts,
flows, threats, operational procedures. Alternatives are then considered and decisions recorded
(ADR). LLM creates options and identifies trade-offs, but does not assign business priorities.
Design gate does not check the beauty of the diagram, but the compliance with the requirements and
the completeness of the consequences of [21].

### 7.5. Planning

The plan decomposes the change into verifiable vertical slices. A good task contains: a goal; input
dependencies; exact scope of files/components; requirement and criterion served; test or
verification command; termination condition; rollback. Dependency graph allows you to parallelize
independent tasks, but parallelism is safe only with non-overlapping write scopes and stabilized
contracts.

### 7.6. Implementation

The principle of **minimal sufficient change**. The agent is sent: a relevant fragment of the
specification, architectural restrictions, contractual schemes, affected code, test strategy, and a
list of prohibited actions. Context is selective: Fully loading a repository increases noise, cost,
and the risk of confusing outdated guidance.

### 7.7. Verification

Verification is independent of the authorship of the implementation. Minimum harness:
formatter/linter → type checking → unit and contract tests → integration tests → security scanning
→ conformance review specifications → architecture conformance review → manual checks of
non-automated properties. LLM-review studies show quality comparable to human quality, but not
superior to it; the presence of the specification affects the result of [22]. Therefore, AI-review
is an additional independent channel, and not the only gate.

### 7.8. Convergence

Convergence is a repeatable process for resolving discrepancies among the specification,
implementation, and evidence. There are four outcomes: if the implementation is wrong, fix the
code; if the specification is wrong, follow change control; if the check is wrong, fix the test
or evaluator; if the discrepancy is acceptable, record that decision explicitly. Generating code
once does not complete SDD.

### 7.9. Delivery and observation

Before delivery, migrations, configuration changes, secrets, release notes, rollback, telemetry,
smoke tests are checked. Production deployment is not an implicit continuation of the agent
session, but a separate authority boundary with CI/CD gates and human approval for significant
systems. Once released, observability data is compared with success metrics and NFR; if a
requirement does not have a production measure where it is needed, the specification is incomplete.
This closes the feedback loop: `Intent → Spec → Design → Code → Verification → Observation → Spec'`.

---

## 8. Gates, roles, and authority

### 8.1. Quality gates

The process has obvious breakpoints (the canonical list is `rules/sdlc-gates.md`):

| Gate | When | Pass condition |
| --- | --- | --- |
| Design gate | before specification approval (`standard`/`complex`) | pre-code spec review is complete, the report is saved in the canonical source, and all `BLOCK` findings are resolved |
| Spec approval gate | upon approval of the specification | the user moves the package from `review` to `approved` |
| Plan gate | after drafting the plan | the user approves the plan |
| Convergence gate | before review | code and spec agree: each clause is implemented or deferred with a reason, and there are no orphaned requirements or implementations |
| Review gate | after implementation | post-code review passed, findings closed |
| Security/privacy/licensing gate | on review | secrets/PII/licenses verified; found – `BLOCK` |
| Approval gate | before `commit`/`push`/`merge`/PR/deploy | explicit user permission |
| CI gate | on PR | mandatory checks are green, branch protection is active |
| Observation gate | after rollout | signals from spec have been checked, drift is issued with a new package |

Distinction: pre-code review - review **specifications** (design gate); post-code review - review
of **implementation** before merge (review gate). Report format: `BLOCK` (cannot merge) / `FIX`
(fix to merge) / `NIT` (small). `BLOCK` are closed before moving on.

### 8.2. Agent Roles

| Role | Responsibility | Prohibited combination |
| --- | --- | --- |
| Analyst | clarification of intent, requirements, uncertainty | does not assert his own hypotheses |
| Architect | alternatives, ADR, quality attributes | does not change production without a plan |
| Planner | decomposition and dependency graph | does not expand scope |
| Implementer | code and tests in the approved scope | does not change spec after the fact |
| Reviewer | conformance, defects, safety | does not approve of its own implementation |
| Evaluator | checks and evidence | does not weaken criteria for the sake of pass |
| Release agent | preparing release evidence | doesn't do production deploy without gate |

Roles can be filled by one person or by multiple models, but their context and authority must be
logically distinct. group of isolated subagents is a technical form of role separation (§9.2,
§14.2).

### 8.3. Agent contract

Each role is described by a contract: inputs, allowed actions, actions with confirmation,
prohibited actions, outputs. Example:

```yaml
role: implementer
inputs: [approved_spec, accepted_adrs, approved_plan_task, relevant_code_context]
allowed: [read_repository, edit_task_scope, run_safe_checks]
requires_confirmation: [add_dependency, change_public_contract, database_migration]
forbidden: [edit_approved_spec, weaken_tests, read_secrets, commit_or_push, deploy]
outputs: [diff, command_log, verification_evidence, residual_risks]
```

### 8.4. Authority boundaries

The agent autonomously reads, analyzes, drafts, runs secure tests, and suggests changes.
Confirmation is required for: changes to an approved specification; adoption of ADR; adding a
dependency; changes to the public contract; data migration; `commit`/`push`/`merge`; secrets and
infrastructure; release and deploy. Boundaries are provided not only by instructions, but also by
technical means: filesystem permissions, MCP scopes, protected branches, required checks,
environment protection, IAM. **Hard controls are more important than promises in the prompt.**

### 8.5. Context compilation

Before the agent action, the context bundle is assembled:

```text
B_r = S_r ∪ A_r ∪ C_r ∪ K_n ∪ P_r
```

where `S_r` is the relevant requirements, `A_r` is the architectural decisions, `C_r` is the
contracts, `K_n` is the local code environment, `P_r` is the applicable policies. Bundle is
minimal, but sufficient: instead of an indiscriminate RAG, policy-aware retrieval is used
(regulatory status, version, scope and contradictions are more important than simple semantic
proximity).

---

## 9. Verification and evidence

### 9.1. Evidence-based completion

The task was not completed as stated by the agent. Required evidence bundle: diff; traceability
report; formatter/linter/type checker results; test reports and coverage; security scan;
architecture checks; recording manual checks; unresolved risks; reviewer's verdict. Evidence is
reproducible: commands, tool versions, and environment assumptions are specified.

### 9.2. Negative space and group roles

Most defects occur not in the described happy path, but in the missing space: missing data, request
retry, timeout, partial failure, race, version change, permission revoked. A specification review
must ask questions: what should never happen; what remains unchanged; how the system behaves when
repeated; which operations are atomic; what is the degradation; where is the limit of trust; How is
the violation detected? Obstacle analysis formalizes undesirable situations that violate a goal, an
environmental assumption, or a [23] requirement.

The technical form of this principle is **group of isolated subagents with zero context**: each
person sees only the spec text and their instructions, without history, code and other personas.
This eliminates the conformity of the general context and separates the roles (§14.2).

### 9.3. Inspector's check

LLM-evaluator can make mistakes, so the order of trust is: deterministic checks → formal checks →
executable tests → static analysis → rule-based evaluation → LLM-review with citing evidence →
unstructured model evaluation. The model is not asked to “check quality”; it is given a rubric and
for each finding it is required to indicate the requirement ID, file, line, consequence and method
of reproduction.

---

## 10. Change management and brownfield

### 10.1. The specification is not immutable

Change cycle: change request → impact analysis → draft spec update → design/ADR revision →
verification plan update → approval → implementation → convergence → superseding the old version.
Rewriting a requirement without history destroys causality: it records why the commitment changed,
who made the decision, and what artifacts are affected.

### 10.2. Volatility and architectural drift

What is dangerous is not the fact of changes, but the loss of connections between them and the
architecture: degradation of requirements–architecture traceability worsens impact analysis and
contributes to the drift of [24].

### 10.3. Brownfield SDD

In the current system, documentation cannot be honestly declared to be the source of truth until it
is verified against code and operations. Onboarding includes: repository reconnaissance;
highlighting public contracts; restoration of architectural boundaries; inventory of tests and CI;
comparison of docs with actual behavior; labeling facts/hypotheses/proposed state; creating a
baseline spec. Baseline does not have to describe everything: it is enough to cover the affected
areas and gradually expand the verified knowledge surface.

---

## 11. Security, privacy, licenses

- **Security by specification.** Security appears at the requirements and design level, and not
  just in the scanner after implementation. Threat modeling links assets, trust boundaries,
  threats, security requirements and audits; model-based STRIDE allows you to specify threats as
  properties of the [25] architectural model. Each security requirement has an owner, a
  verification method, and a residual risk. An agent is prohibited from compensating for a failing
  security check by disabling a rule or expanding an exception.
- **Privacy and compliance.** A regulatory requirement goes through levels of abstraction: legal
  norm → system obligation → architectural solution → data control → evidence [26][27]. Regulatory
  sources are presented as traceable upstream artifacts, and are not inserted into prompts without
  provenance.
- **IP and data.** Spec package may contain trade secrets and personal information. Required: data
  classification; allowlist content for external models; redaction; accounting of the policy
  provider; audit log; checking dependency licenses; prohibition of sending secrets; separation of
  production and development credentials.
- **Responsibility.** AI is not a bearer of organizational responsibility: acceptance of a
  significant risk belongs to an authorized person, and this is recorded in the evidence bundle as
  a human decision point.

---

## 12. SDD Metrics

LOC and generation rate are insufficient: they do not measure value and may be negatively
correlated with maintainability. SDD measures compliance flow:

- **Specification:** requirement testability ratio; ambiguity density NFR coverage; decision
  coverage (share of architecturally significant changes with ADR); unknown closure rate.
- **Traceability:** `TC = |R_linked| / |R_approved|` (proportion of approved requirements
  associated with a minimum of implementation and verification); orphan code changes; orphan tests;
  broken links; mean time to impact analysis.
- **Convergence:** number of iterations up to `Converged`; defect escape rate; share of findings by
  spec/code/test categories; time from disagreement to decision; rework ratio; number of spec
  changes since implementation began. A high number of late changes is not always bad (effective
  learning); negative signal - change without preserved rationale.
- **AI:** acceptance rate of changes after review; hallucinated API rate; unauthorized action
  attempts; context retrieval precision; findings confirmed by deterministic evidence; cost per
  verified change; human review time per risk class.

Metrics are segmented by task type and model: the average across all jobs hides the differences
between documentation, refactoring, and critical logic.

---

## 13. Levels of maturity

| Level | Title | Signs |
| --- | --- | --- |
| 0 | Prompt-driven | task in chat, no artifact code, manual check |
| 1 | Documented | there are requirements and acceptance criteria, the connections are not systematic |
| 2 | Traceable | requirements, ADRs, tasks, commits and tests are associated with ID; impact analysis available; review gates |
| 3 | Executable | part of the specification - diagrams, contract tests, BDD, property tests, fitness functions; evidence is automated |
| 4 | Agent-governed | specialized agents for roles and permissions; orchestrator compiles the context; independent evaluators; CI hard gates |
| 5 | Adaptive | production telemetry is linked to requirements and initiates variance analysis; optimization based on verified change metrics |

The transition is consistent: multi-agent orchestration without basic traceability only scales
chaos. The `ai-sdlc` reference implementation covers levels **2–3** and a significant part of level
**4**: a typed traceability graph with orphan detection, a canonical specification package with a
full life cycle of statuses, an evidence bundle on the gate, role contracts and context
compilation, roles through group (pre-code and post-code reviews), security/privacy/licensing-gate
and CI-gate. Level 5 elements (closure of production telemetry in spec) are implemented as
observation loop (§14.2); filling them with specific telemetry as they are implemented in target
projects.

---

## 14. Reference implementation kit `ai-sdlc`

### 14.1. What is a kit and how is it installed?

`ai-sdlc` is a portable set of templates and `bootstrap.sh` script that **idempotently** applies
harness to any git repository. Three equivalent inputs: `bootstrap.sh`, prompt for a new chat and
TRAE-skill. The installation is described in `ONBOARDING.md`, acceptance criteria in
`CHECKLIST.md`.

harness **agent-agnostic**: flag `bootstrap.sh --host NAME` (default `trae`) selects the harness
adapter from `template/hosts/<NAME>/host.conf`. Canonical content is placed in the **neutral root**
of the host (`HOST_NEUTRAL_ROOT`), rules - in the rules directory, skills - in the skill directory
of the host; so the process core does not depend on the agent, and `sdlc-core.md`/`sdlc-gates.md`
are addressed through tokens (`{{NEUTRAL_ROOT}}`, etc.). Unknown host - fail-first, before writing
to the target repository.

The harness composition selects the `--mode full|lite` flag: `full` is the default, `lite` is a
shorthand set for a small single-owner project (§14.6).

Layout for reference host `trae`:

```text
.trae/rules/sdlc-core.md        alwaysApply rules (source-of-truth hierarchy, workflow, gates, secrets)
.trae/rules/sdlc-gates.md       conditional rules (gate scenarios)
.trae/mcp.json                  merge/create the archcore MCP server entry
AGENTS.md                       managed block (ai-sdlc-toolkit:start/end markers)
.trae/ai-sdlc/playbooks/*.md    polyglot test/lint/build commands by stack
.trae/ai-sdlc/agents/egm-*.md   pre-code review personas (read-only)
.trae/ai-sdlc/spec-package/*.md specification package, traceability, evidence, security, observation
.trae/ai-sdlc/contracts/*.md    role and subagent contracts (input/output/permission)
.trae/ai-sdlc/context/*.md      context compilation for each role by scope
.trae/ai-sdlc/metrics/*.md      SDD metrics
.trae/ai-sdlc/tools/sdd_audit.py read-only traceability and metrics audit
.trae/skills/egm-review/        pre-code specification review skill
.gitignore                      .sdlc-backup-*/ entry
.sdlc-backup-A/                 backup of affected files (state A)
```

With `--with-ci` a workflow template is added; the template **does not give an “empty” green
gate**: while the steps are not configured for the stack, the job reports the need for
configuration and crashes.

### 14.2. Map “SDD concept → artifact kit”

| Methodology concept | Artifact kit |
| --- | --- |
| Host as Adapter (§4.2) | `template/hosts/<NAME>/host.conf` + registry `hosts.conf`; `bootstrap.sh --host` |
| Standing instructions (host) | host rules: `sdlc-core.md` (always), `sdlc-gates.md` (conditional) |
| Knowledge plane, canonical source | Archcore `MCP` — `.archcore/` (specs/ADR/rules/plans) |
| Canonical specification package (§5.3) | `template/spec-package/` - `SPEC`/`PLAN`/`DESIGN`/`RESEARCH`/`EVIDENCE`/`TRACE`, template `SPEC.tmpl.md` |
| Life cycle of statuses | `draft → review → approved → implemented → verified → superseded` (+`rejected`); encoding `status` (instrument) + field `lifecycle:` (§5.3) |
| Typed traceability graph (§6.1) | `spec-package/traceability.md` — types `satisfies`/`refines`/`implements`/`verifies`/…, matrix, orphan detector, blast radius |
| Source of truth and locus | hierarchy in rules; `DOC_ROOT` is substituted into the template |
| Orchestration plane | SDD life cycle: `intake → discovery → spec → design → plan → implementation → convergence → verification → delivery` |
| Design gate, roles, negative space, reviewer check (§9.2–9.3) | `egm-review` + 4 personas `egm-{zoom-out,comprehension,critic,readiness}` |
| Convergence (§7.8) | stage/gate in `spec-package/README.md` and `sdlc-gates.md`; record in evidence bundle |
| Review gate | review-skill of host agent (post-code) |
| Evidence-based completion (§9.1) | `spec-package/evidence-bundle.md` (“verifier check”), stored in `.archcore/` (`process/evidence`) |
| Verification plane | playbooks (`playbooks/*.md`) + CI template |
| Agent contract (§8.3) | `template/contracts/README.md` - `input`/`output`/`reads`/`writes`/`may`/`must-not`/`failure` + planes |
| Context compilation (§8.5) | `template/context/compilation.md` — context assembly by scope |
| Authority boundaries (§8.4) | approval gates in the rules; prohibitions `commit/push/merge/PR/deploy`, secrets |
| Security/privacy/licensing (§11) | `spec-package/security-checklist.md` + security gate (`sdlc-gates.md`) |
| Delivery / observation loop (§7.9) | `spec-package/observation-loop.md` — `delivery → observe → feedback → drift` |
| SDD Metrics (§12) | `template/metrics/sdd-metrics.md` + read-only `template/tools/sdd_audit.py` (`make audit REPO=…`) |
| Gate scripts | `template/rules/sdlc-gates.md` (9 gate) |
| Delivery plane (hard controls) | `template/ci/sdlc-gates.yml.tmpl`, `branch-protection.md` |
| Project-specific without core fork | profiles `template/profiles/<name>/` |
| Scaling the process by risk (§3.3) | installation mode `--mode full|lite`: `lite` - reduced composition (§14.6), solution `D-k47` |
| Causality of core decisions | `DECISIONS.md`, `CHANGELOG.md` |
| Idempotency and integrity | `bootstrap.sh`, `Makefile verify` |
| Onboarding/brownfield | `ONBOARDING.md` (recon → params → apply → archcore init → verify) |

### 14.3. Pre-code review of the specification (design gate)

As described in §8.2 and §9.2, `egm-review` launches a **group of read-only subagents**. Each receives
only the path to the spec file and its assigned persona, with no conversation history, code, or
other personas. The four personas look for different kinds of risk:

| Persona | Focus |
| --- | --- |
| `zoom-out` | place in the system, invariants, scope boundaries, dependencies |
| `comprehension` | unambiguity and completeness of the contract, hidden assumptions |
| `critic` | false assumptions, counterexamples, edge cases, contradictions |
| `readiness` | verifiability, failure behavior, readiness for plan; verdict `GO/GO-WITH-FIX/NO-GO` |

Findings format `[BLOCK|FIX|NIT] <section> - <finding> - <rationale>`. Subagents read spec **read-only**; report
in the canonical source **written by a single orchestrating agent** (writer-of-record role).
Failure behavior is specified explicitly: there is no subagent tool - stop (the review is not
replaced by reasoning in the general context); no spec file or personas - stop.

### 14.4. Profiles, phases and scaling

- **Profiles.** The specificity of the family of projects is expressed by the `--profile NAME`
  profile: the profile **supplements** the core (additive), and does not replace it - it adds
  rules (`template/profiles/<NAME>/rules/*.md`) and settings (`profile.conf`: `DOC_ROOT_DEFAULT`,
  `RUN_GRAPHIFY_INSTALL`). Unknown profile - fail-first, before writing to the target repository.
  The core remains project-agnostic.
- **Playbooks.** `test/lint/build/typecheck` commands on stacks (python, node, ios, android,
  kotlin-jvm) with the “no silent defaults” rule: scheme/board/flavor-dependent values are
  defined explicitly and indicated in the report.
- **Implementation phases.** Phase 0 - kit; Phase 1 - rules + MCP + Archcore + pre-code review +
  canonical specification package and traceability; Phase 2 - code map (Graphify), visualization
  (Archify), CI and branch protection; Phase 3 - hooks, multi-module topology, semantic pass and
  filling the observation loop with real telemetry of target projects. The contracts, context,
  metrics, evidence, security and observation loop artifacts are already implemented in the core
  (available in Phase 1).
- **Process update.** Edits are made to `template/`, then rolled out idempotently by `bootstrap.sh`
  to the target repositories; core decisions are fixed in `DECISIONS.md`.

### 14.5. Optional UI review layer

For custom UI surfaces, the methodology allows an **additional, optional** review layer (`audit →
harden → adapt → clarify`) before merge. It is not a core, does not replace the core SDD and
Archcore loop, and keeps Archcore as the source of truth for requirements; its value comes from
having a real visual/runtime-gate. Without UI proof, the value is close to zero.

### 14.6. Mode `lite` - shortened harness

A full harness is overkill for a small one-owner project. The `--mode lite` mode puts a **reduced
composition of the same process**, and not a separate methodology: the specification in
`.archcore/`, owner consent before code, tests and the prohibition of publication without
permission remain. The installer puts one rule `<RULES_DIR>/ai-sdlc-lite.md`, a short managed
block, an Archcore MCP config, a manifest and a line in `.gitignore`; `sdlc-core.md`,
`sdlc-gates.md` and the rest of the `full` composition are not installed.

Composition selection (`D-k47`):

|  | `full` (default) | `lite` |
| --- | --- | --- |
| When to choose | team, multiple modules, risk to data, money or rights | one owner, small project |
| Specification and agreement before code | yes | yes |
| Pre-code review of the specification (design gate, §14.3) | yes | no |
| Evidence bundle, convergence, profiles, CI template | yes | no |
| Plan after acceptance | stored | is deleted (the result is stored by the specification) |
| Problem size | `small`/`debug`/`standard`/`large` | `small`/`debug`/`standard` |

The mode is stored in `manifest.json` (field `mode`) and changes in both directions: only unchanged
files from the manifest are deleted, the manifest is written last, so the interrupted transition
can be repeated. Mode one per repository - the root file of instructions is shared between hosts;
the “experimental” status is retained until the pilot on the project for which the rule was
written. Implementation - `SPEC-LITE-001` (`.archcore/lite/lite-mode.spec.md`), coverage -
`tests/test_round19_lite.py`.

---

## 15. Synthetic example (end-to-end)

Function of exporting transactions to CSV, carried out through the methodology.

**Intake.** Type - feature; scale - `standard`; risk - medium (user data, but reversible).
Specification and pre-code review required.

**Discovery + Specification.** Specified: access subject, data range, time format, locale, volume,
masking, line order, timeout behavior, audit.

- `R-CSV-01`: An authorized user is requesting to export the current selection.
- `R-CSV-02`: export applies the same tenant and role filters as the screen.
- `R-CSV-03`: columns and format are specified by the versioned scheme.
- `R-CSV-04`: values starting with formulas are escaped (protection against CSV injection).
- `Q-CSV-01`: up to 100,000 rows are processed asynchronously; The UI receives a job ID.
- `Q-CSV-02`: The link is time-limited and does not contain credentials.
- `OBS-CSV-01`: Duration, size and outcome are measured without sensitive content.

**Design gate.** group of personas gives findings; `critic` reveals negative space (job repetition,
partial worker failure, race when access is revoked), `readiness` checks failure behavior and
issues a verdict. Implementation does not begin until `BLOCK` is closed.

**Architecture + ADR.** Alternatives: synchronous HTTP response (simple, but not scalable);
asynchronous job + object storage (scaled, re-fetched); streaming (less storage, but more difficult
retry and audit). The second one is selected; ADR captures the queue, idempotency key, object key
format, TTL, failure policy.

**Planning.** The plan is decomposed into vertical sections (request API, worker, storage adapter,
presigned link, telemetry) with a dependency graph and non-overlapping write scopes.

**Implementation.** Minimal sufficient change across vertical sections of the plan (request API,
worker, storage adapter, presigned link, telemetry).

**Convergence.** Code and specification are brought into mutual conformity before review:
discrepancies are classified (code-wrong / spec-wrong / test-wrong / acceptable); if necessary, the
spec is updated through the change control, and not by adjusting the test.

**Verification.** check harness: contract test for request/job status; authorization test between
tenants; property test on CSV escaping; integration test queue–worker–storage; load test 100,000
lines; telemetry assertion; manual spreadsheet smoke test. Evidence bundle is built with commands
and versions.

**Trace.**

```text
R-CSV-01..04 satisfies O-12
Q-CSV-01..02 satisfies O-12
OBS-CSV-01 satisfies O-12
ADR-027 refines R-CSV-01
API, Worker, StorageAdapter implements R-CSV-01..04
CT-14, SEC-09, PT-06, LT-03 verifies R-CSV-01..04
csv_export_duration, csv_export_failures verifies OBS-CSV-01
```

The example shows: the value of SDD is not in the volume of text, but in the clarity of
obligations, decisions and evidence.

---

## 16. Antipatterns

- **Spec theater** - documents are available, compliance with the code is not checked; spec is
  corrected after merge to match the already accepted behavior.
- **Generated certainty** - LLM turns an incomplete request into a confident, detailed document.
  Counteraction: marking fact/hypothesis/decision/unknown and stakeholder review.
- **Test laundering** - when a test fails, the expected result is changed instead of analyzing the
  requirement. Reaction: the test is related to the requirement ID; changing assertion requires a
  spec decision.
- **Monolithic specification** - a single huge file is poorly reviewed and creates version
  conflicts. Solution: modular spec packages, stable IDs, typed links.
- **Universal ceremony** - same process for typos and payment ledger migration. Solution:
  Risk-based setting.
- **Agent as authority** - the agent himself formulates the requirement, chooses the architecture,
  writes the code, changes the tests and approves the release. Counteraction: separation of roles
  and writer-of-record.
- **Context dumping** - the entire repository and all documentation are transferred to the model.
  Solution: context compilation using trace graph and dependency neighborhood.
- **Conflation of plan and truth** - the plan is considered a specification of the result. The plan
  changes without change control; spec - only through it.

---

## 17. Final provisions

1. SDD is a managed compliance architecture, not a documentation format.
2. The specification is a multi-layered knowledge system: intent, behavior, quality, contracts,
   architecture, verification.
3. In AI-native development, SDD compensates for the probabilistic nature of LLM through
   constraints, traceability, independent verification and authority boundaries.
4. Natural language is necessary, but for critical areas it is supplemented by controlled language,
   executable contracts and formal models.
5. Architecture, code and tests are projections of one change contract.
6. A mature process supports a typed trace graph and returns production evidence to specification.
7. The AI agent is a performer of a limited role, and not a single autonomous subject of the life
   cycle.
8. Hard controls in Git, CI/CD, IAM and environments are more important than promises in the
   prompt.
9. **agent-agnostic** methodology: contract is portable, host is adapter (§4); The reference
   implementation `ai-sdlc` shows one way to bring the contract to artifacts.
10. The main metric of SDD is not the generation speed, but the cost, time and reliability of
    obtaining a **verified change**.

When implementation can be done almost instantly, the ability to clearly articulate commitments,
preserve causality of decisions, automatically check compliance, and safely change the system
creates a sustainable advantage. In this sense, the specification is not a preface to the product,
but its long-term intellectual architecture.

---

## Appendix A: Specification Template

```markdown
---
title: <specification title>
status: draft | accepted        # coarse Archcore status (persisted through MCP)
---

# Meta

id: SPEC-<id>
lifecycle: draft | review | approved | implemented | verified | superseded | rejected
owner: <role/person>
created: YYYY-MM-DD
locus: <DOC_ROOT>

# Problem
# Intended outcomes
# Stakeholders
# Scope
# Non-goals
# Glossary
# Assumptions and unknowns

# Functional requirements
## R-001
Statement:
Rationale:
Priority:
Verification:

# Quality attributes
## Q-001
Source:
Stimulus:
Environment:
Artifact:
Response:
Measure:

# Business rules
# Scenarios
# Contracts
# Architecture impact
# Security and privacy
# Data and migration
# Observability
# Acceptance criteria
# Verification plan
# Rollback
# Trace links
```

## Appendix B. Quality gate checklists

### Before design

- [ ] Problem confirmed.
- [ ] Scope and non-goals are defined.
- [ ] The terms are clear.
- [ ] Requirements are atomic.
- [ ] Faulty and borderline scenarios are described.
- [ ] NFRs are measurable.
- [ ] Unknowns have a disposition.
- [ ] Verification methods are assigned.

### Before implementation

- [ ] Impact analysis completed.
- [ ] Alternatives have been considered.
- [ ] ADR accepted.
- [ ] Contracts are defined.
- [ ] Threat model updated.
- [ ] Migration and rollback are defined.
- [ ] Tasks are related to requirements.
- [ ] Write scopes do not conflict.

### Before merge

- [ ] All mandatory checks are green.
- [ ] Spec conformance review is completed.
- [ ] Architecture review completed.
- [ ] BLOCK findings are missing.
- [ ] Evidence bundle is reproducible.
- [ ] Documentation and trace links have been updated.
- [ ] Residual risks are accepted by an authorized person.

### Before production

- [ ] The Artifact is signed and identifiable.
- [ ] Configuration and secrets have been checked.
- [ ] Backup/migration rehearsal performed if necessary.
- [ ] Rollback is available.
- [ ] Smoke tests are defined.
- [ ] Telemetry and alerts are active.
- [ ] Human approval has been received for the required risk tier.

## Appendix C. Minimum Terminology

**Acceptance criterion** is a checked condition, under which a part of the requirement is
considered accepted.

**Agent host** — agent execution environment (instructions, procedures, tools, subagents, hooks).

**Architecture Decision Record** is a compact record of the context, decision, alternatives and
consequences of an architectural choice.

**Conformance** is the relationship of conformity of an implementation or artifact to a normative
statement of a specification.

**Convergence** - iterative elimination of discrepancies between specification, implementation and
evidence.

**Evidence** is a reproducible test result that supports a statement of conformance.

**Fitness function** - automated verification of an architectural property.

**Gate (quality gate)** is a point in the process where it is prohibited to proceed further without
fulfilling the condition.

**Invariant** is a property that is true for all valid states or transitions.

**Locus** is the canonical documentation of the project (`DOC_ROOT`).

**Non-goal** is an explicitly excluded goal that limits the scope of change.

**Specification package** is a versionable set of interrelated artifacts that define a change.

**Traceability** is the ability to establish and use provenance, implementation, and verification
relationships between engineering artifacts.

**Verification**—establishing compliance of the created artifact with the specification.

**Validation** - establishing whether the system solves a valid stakeholder problem.

**Writer-of-record** is the only agent that has the right to write to the canonical source of
truth.

---

## Note about sources

The theoretical sections draw on the publications listed below. Sources are given without changes
from the original edition of the document.

## References

1. [Leveraging LLMs to Automate Software Architecture Design from Informal
   Specifications](https://ieeexplore.ieee.org/document/11014997/) - Designing a software
   architecture starting from specifications and requirements is a time-consuming ...
2. [Clarity Is Not Assumed: Understanding LLM-Based Code Generation under Ambiguous
   Requirements](https://dl.acm.org/doi/10.1145/3832783.3834403) - Software requirement ambiguity
   is ubiquitous in real-world development, stemming from the inherent i...
3. [Hallucination in LLM-Based Code Generation: An Automotive Case
   Study](https://ieeexplore.ieee.org/document/11391125/) - Large Language Models (LLMs) have shown
   significant potential in automating code generation tasks of...
4. [On Mitigating Code LLM Hallucinations with API
   Documentation](https://ieeexplore.ieee.org/document/11121691/) - In this study, we address the
   issue of API hallucinations in various software engineering contexts. ...
5. [Well-Formed Quality of System Requirements for Verifying to ISO 29148-2018: A Natural Language
   Processing (NLP) Based Framework and Quantitative
   Metric](https://asmedigitalcollection.asme.org/IDETC-CIE/proceedings/IDETC-CIE2024/88353/V02BT02A013/1208775)
   - The system requirements directly affect the quality, cost, and performance of system
   architecture de...
6. [The Metamorphosis of Systems Engineering through the evolution of today’s
   standards](https://ieeexplore.ieee.org/document/8544426/) - Within aggressive dynamic markets,
   products today are becoming more complex as they manage rapid tec...
7. [On systematically building a controlled natural language for functional
   requirements](https://link.springer.com/10.1007/s10664-021-09956-6) - Natural language (NL) is
   pervasive in software requirements specifications (SRSs). However, despite ...
8. [An Empirical Investigation of Requirements Engineering and Testing Utilizing EARS Notation in
   PLC Programs](https://link.springer.com/10.1007/s42979-025-03843-3) - Regulatory standards for
   engineering safety-critical systems often demand both traceable requirement...
9. [Sedeve-Kit, a Specification-Driven Development Framework for Building Distributed
   Systems](https://arxiv.org/abs/2509.11566) - Developing distributed systems presents significant
   challenges, primarily due to the complexity intr...
10. [A logical approach to systems engineering artifacts: semantic relationships and dependencies
    beyond traceability—from requirements to functional and architectural
    views](http://link.springer.com/10.1007/s10270-017-0619-4)
11. [Using Behavior-Driven Development (BDD) for Non-Functional
    Requirements](https://www.mdpi.com/2674-113X/3/3/14) - In software engineering, there must be
    clarity in communication among interested parties to elicit v...
12. [Analysis of Behavior-Driven Development: A Thematic
    Synthesis](https://link.springer.com/10.1134/S0361768824700713) - Behavior-driven development
    (BDD) has been gaining relevance since its inception due to its focus on...
13. [Using Architecture Decision Records in Open Source Projects—An MSR Study on
    GitHub](https://ieeexplore.ieee.org/document/10155430/) - Architecture decision records (ADRs)
    have been proposed as a resource-efficient means for capturing ...
14. [Semantic Modeling of Architecture Decision Records to Enable AI-based
    Analysis](https://ieeexplore.ieee.org/document/10589877/) - In recent years, architecture
    decision records (ADRs) have emerged as a lightweight way to capture i...
15. [A New Era of Silicon Prototyping in Computer Architecture
    Research](https://www.semanticscholar.org/paper/0403c0e16a44aabd610ec269d25266cf6762aeac)
16. [Research Posters Summer
    2011](https://www.semanticscholar.org/paper/e8181d1c53cc68cb5a0b8ad1a76ff090153a399f)
17. [Requirements Traceability Tools and Issues in Very Small Entities: A Systematic Literature
    Review and a Tool Proposal](https://ieeexplore.ieee.org/document/10568284/) - Traceability is a
    crucial activity of software engineering because it allows stakeholders to track t...
18. [A Systematic Literature Review of Issue-Based Requirement
    Traceability](https://ieeexplore.ieee.org/document/10036417/) - Issue reports are software
    artifacts that often specify the changed requirements of software systems...
19. [Ontology-based NLP tool for tracing software requirements and conceptual models: an empirical
    study](https://link.springer.com/10.1007/s00766-025-00447-4) - Software traceability refers to
    maintaining, using, and generating traces among software artefacts—i...
20. [Software Quality Attributes in Requirements
    Engineering](https://www.mecs-press.org/ijitcs/ijitcs-v17-n4/v17n4-4.html) - As software
    systems continue to grow more complex, evaluating software quality becomes increasingly ...
21. [AI in Requirements Engineering, Software Design, and Software Architecture: A Systematic
    Mapping Study (2020–2026)](https://ieeexplore.ieee.org/document/11541813/) - AI support for
    requirements engineering, software design, and software architecture has shifted from...
22. [Evaluating the Source Code Review Performance of LLM-based AI
    Chatbots](https://ieeexplore.ieee.org/document/11253974/) - Source code review plays a critical
    role in ensuring software quality by identifying bugs early in t...
23. [Obstacle Analysis in Requirements Engineering: Retrospective and Emerging
    Challenges](https://ieeexplore.ieee.org/document/10855876/) - With the growing adoption of
    AI-based systems, effective risk management is more important than ever...
24. [Using NLP-Based Traceability Recovery to Reduce Architectural Complexity from Requirement
    Volatility in Software
    Systems](https://shanlaxjournals.in/journals/index.php/sijash/article/view/10469) - This study
    addresses the problem of requirements–architecture traceability deterioration in software...
25. [Specification, detection, and treatment of STRIDE threats for software components: Modeling,
    formal methods, and tool
    support](https://linkinghub.elsevier.com/retrieve/pii/S1383762121000631) - Abstract The
    existence of security threats in software designs can significantly impact the safe and...
26. [Systematic Mapping Study on Requirements Engineering for Regulatory Compliance of Software
    Systems](https://linkinghub.elsevier.com/retrieve/pii/S0950584924002271) - Context: As the
    diversity and complexity of regulations affecting Software-Intensive Products and Se...
27. [Privacy by design: Aligning GDPR and software engineering specifications with a requirements
    engineering approach](https://linkinghub.elsevier.com/retrieve/pii/S095058492500285X) -
    Context: Consistent requirements and system specifications are essential for the compliance of
    softw...
