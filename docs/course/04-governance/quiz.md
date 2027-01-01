**English** | [Русский](quiz.ru.md)

# Module 04 - Self Test

Answer the questions before reading the Answers section.

1. List the nine gate SDLCs in order of completion.

2. What does finding level `BLOCK` mean and what do they do with it before merging?

3. What is the difference between `egm-review` and host agent review-skill?

4. At what stages is the evidence bundle required? What makes a proof "accepted"?

5. The secret found in the diff - what effect does it cause and how to eliminate it correctly?

6. Name three types of drift and briefly define each.

7. How to correctly document the found drift? What happens to the old specification package?

8. Define the metrics `trace completeness` and `orphan count` and their targets.

9. What is the invariant of planes when separating the powers of roles?

10. What does the line `context: scope=standard, sources=[...], graph=off` mean and why declare it?

## Answers

1. design gate → spec approval gate → plan gate → convergence gate → review gate →
   security/privacy/licensing gate → approval gate → CI gate → observation gate.

2. `BLOCK` - “you can’t die.” Blocking findings are closed before merge (at design gate - before
   plan gate); not closed `BLOCK` stops progress. `FIX` - fix before merge or explicitly postpone
   with a reason; `NIT` is an optional detail.

3. `egm-review` - pre-code: design review of the specification group read-only personas with zero
   context (design gate). review-skill of the host agent - post-code: review of the implementation
   by diff before the merge (review gate).

4. Required at design/implement/review/security/release. A proof is accepted if it is reproducible
   and is not obtained by the same action that is being verified (“verifier’s verification”); lack
   of required proof = gate failed.

5. The secret is in the diff - `BLOCK`. Correct solution: remove the value and leave only a
   reference to the environment variable; The MCP config and code do not contain secrets, only env
   links.

6. spec-drift - code/behavior has moved away from the specification; observation-drift - reality
   does not confirm assumptions/outcomes; temporal-drift - the specification is out of date in time
   (dependencies, environment).

7. The drift is formalized by a new package (or editing the current one via MCP `update_document`
   with justification), and not by “silent” code editing. The old packet is marked `superseded`
   with the link `supersedes`, and the cycle is repeated.

8. trace completeness—the proportion of requests that have ≥1 `implements` and ≥1 `verifies`
   connections, ÷ total requests; benchmark ≥ 0.9. orphan count — number of orphan requirements +
   orphan implementations
   + orphan documents; landmark 0 (or explained in the evidence bundle).

9. The writer in the Knowledge plane (aka Orchestrator) is not the sole author of the verification:
   verification roles are read-only and receive zero context, so a solution that changes
   requirements and code does not verify itself.

10. The line captures the explicitly collected role context under the scope of the task: what
    sources are loaded (Knowledge/Execution/Verification) and whether the code map is enabled
    (`graph=on|off`). It is announced so as not to drag unnecessary things into context and not to
    lose normative sources; Every statement in the report cites a source, otherwise it is a labeled
    assumption.
