**English** | [Русский](README.ru.md)

# Capstone - end-to-end project

The final project of the course: to carry out a real change through the **full life cycle of
AI-SDLC** in a sandbox with an applied harness and (for the role of a contributor) expand the kit
itself. Capstone doesn't add new theory - it checks that you can apply modules 00-05 in their
entirety without breaking gates and invariants.

## Goal

- Collect a specification package, implement it, combine the code and spec (convergence) and
  confirm the result with an evidence bundle - with traceability without orphan.
- (Part B) Extend the kit with a new host adapter and profile, while maintaining idempotency (`make
  verify` green) and portability.

## Prerequisites

- Completed modules [00](../00-orientation/README.md) – [04](../04-governance/README.md) (for part
  B – also [05](../05-contribute/README.md)).
- Variables:

  ```bash
  export KIT=<PATH_TO_AI_SDLC>
  export SANDBOX=/tmp/ai-sdlc-sandbox
  ```

- In `PATH`: `bash`, `git`, `python3`, `archcore`; optional `shellcheck`.
- Sandbox `$SANDBOX` - git repository (created in lab 00).

## Limitations

- Nothing in the target repository is edited “bypassing” the process: canonical documents are only
  edited through Archcore MCP (`create_document`/`add_relation`/`update_document`).
- `commit` / `push` / `merge` / PR / deploy - **only with explicit permission** (approval gate).
- Secrets and `.env` are not readable; Prompts, logs and MCP config are not included.
- Kit in part A does not change; in part B - changes only in `template/`.

---

## Part A - End-to-End Change (Operator)

Take a small but real task and take it through all nine stages. Example topic: in the sandbox
(Node) add the `slugify` utility with regulatory requirements and tests.

### Tasks

1. **Intake / Discovery.** Record the report lines and collect the task boundaries:

   ```text
   triage:  scope=standard, loading=design,plan,tdd,review
   context: scope=standard, sources=[docs/spec/...], graph=off
   ```

2. **Specification.** Build a package in `.archcore/` via MCP: `SPEC.md` by
   [SPEC.tmpl.md](../../../template/spec-package/SPEC.tmpl.md) with normative clauses `R-001…`
   (MUST/SHOULD/MAY), criteria `AC-001 ← R-001` and Trace links section. Status `draft → review`.

3. **Design gate.** Conduct a Goldfish review (`egm-review`): group read-only personas
   (`egm-zoom-out`, `egm-comprehension`, `egm-critic`, `egm-readiness`) in parallel, findings
   `[BLOCK|FIX|NIT]`. The report is written only by the orchestrator, in `.archcore/`
   (`process/reviews`). Close all `BLOCK`.

4. **Spec approval gate.** Raise the status of package `review → approved` (`lifecycle:` in section
   `# Meta`) by receiving explicit user approval.

5. **Architecture & design / Planning.** Enter `DESIGN.md`/ADR if necessary. Build `PLAN.md` with
   task decomposition and acceptance; go through **plan gate**.

6. **Implementation.** Implement according to plan in the `tdd` loop: tests first, then code. The
   code does not change until the plan is approved.

7. **Convergence.** Before review, converge the code and spec: each clause is implemented or
   deferred with a reason; there is no “out-of-spec code”; `TRACE` connections restored;
   discrepancies are resolved according to `code-wrong`/`spec-wrong`. Collect **evidence bundle**
   ([evidence-bundle.md](../../../template/spec-package/evidence-bundle.md)): tests, lint,
   assembly, manual checks. Raise your statuses to `implemented`.

8. **Review gate (Verification).** Run the review-skill of the host agent against the branch
   (diff): spec match, lint, tests, edges, security, scope; checking the branch with `.archcore/`
   in both directions. Close `BLOCK`/`FIX`; Reviews without evidence bundle are not approved.

9. **Security/privacy/licensing gate and approval gate.** Check secrets/PII/licenses
   ([security-checklist.md](../../../template/spec-package/security-checklist.md)), write down the
   `security:` evidence section. `commit`/`push`/`merge` - only with permission.

10. **Delivery & observation.** Translate the package to `verified`. Describe how the observation
    loop is closed: what signals are checked after rollout, what will be the reason for a new
    packet, how the drift is formed (`supersedes` connection).

### Traceability control

```bash
make -C "$KIT" audit REPO="$SANDBOX"
python3 "$KIT/template/tools/sdd_audit.py" --repo "$SANDBOX" --trace --metrics
```

### Readiness Criteria A

- [ ] The lines `triage:` and `context:` are fixed; scope is selected according to the “smaller”
      rule.
- [ ] `SPEC.md` contains the regulatory clauses `R-*`, `AC-*` and the Trace links section.
- [ ] Design gate passed: Goldfish report in `.archcore/`, all `BLOCK` are closed.
- [ ] The plan was approved before the first code edit.
- [ ] Convergence is carried out explicitly; discrepancies resolved; records in evidence bundle.
- [ ] Evidence bundle is compiled at design/implement/review/security (reproducible).
- [ ] `sdd_audit.py --trace` does not find any orphan requirements (or none are explained).
- [ ] Statuses brought to `implemented`/`verified`; `lifecycle:` is full.
- [ ] No `commit`/`push`/`merge` without explicit permission.

---

## Part B - kit extension (contributor)

Add a new host adapter and profile to the kit without violating the idempotency invariant.

```bash
cd "$KIT"
cp -R template/hosts/pi template/hosts/acme          # adapter starting point
```

Fill in `template/hosts/acme/host.conf` under the training host: `HOST_STATUS=verify`, neutral root
`.acme/ai-sdlc`, `HOST_MCP_MODE=merge-json`, `HOST_MCP_JSON_KEY=mcpServers`,
`HOST_MCP_TEMPLATE=hosts/acme/mcp.json.tmpl`. Place the MCP template **inside the host directory**
and add the name to `template/hosts/hosts.conf`:

```text
HOSTS="trae codex opencode pi acme"
```

Create a profile `template/profiles/acme/` (`profile.conf` + rules on top of the base ones if
necessary).

### Tasks

1. Build the adapter and profile, respecting the host contract and rules from
   [hosts/README.md](../../../template/hosts/README.md).
2. Check the layout and failures:

   ```bash
   ./bootstrap.sh --repo "$SANDBOX" --host acme --profile acme --dry-run
   ./bootstrap.sh --repo "$SANDBOX" --host nosuchhost --dry-run; echo "exit=$?"   # fail-first
   ```

3. Make sure that the rules do not contain host-specific paths (only tokens).
4. Record the core solution in [DECISIONS.md](../../../DECISIONS.md) (numbered `D-kN`) and the
   composition/behavior change in [CHANGELOG.md](../../../CHANGELOG.md).
5. Run the kit checks:

   ```bash
   make lint
   make verify
   ```

### Readiness Criteria B

- [ ] `template/hosts/acme/host.conf` is full; `HOST_STATUS=verify`; `HOST_MCP_TEMPLATE` — path
      relative to `template/`; The MCP template is located inside the host directory.
- [ ] Hostname added to `hosts.conf`.
- [ ] `--dry-run` puts the harness in the neutral root and **does not write** to the sandbox.
- [ ] An unknown host and the absence of an MCP template with `HOST_MCP_MODE != none` give
      fail-first.
- [ ] `DECISIONS.md` and `CHANGELOG.md` have been updated.
- [ ] `make verify` green; repeated apply is idempotent (`git status --porcelain` is empty).
- [ ] Experimental files have been removed if the adapter was just for training purposes.

---

## Grading rubric

| Level | Sign |
| --- | --- |
| Not passed | `BLOCK` present, gate broken, evidence missing, orphan requirements not explained |
| Threshold | part A is sufficient for the operator role; all criteria A are met |
| Excellent | A+B done; Full traceability, `make verify` and `make lint` green |

## Bottom line

After the capstone, you can: apply a harness to the repository, lead the change through the SDD
loop with gate, assemble a specification package with traceability, confirm the result with
evidence, close the observation loop and (as a contributor) safely develop the kit itself.

One-page extract - [cheat-sheet.md](../cheat-sheet.md); exchange rate index -
[README.md](../README.md).
