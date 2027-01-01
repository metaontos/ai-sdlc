**English** | [Русский](quiz.ru.md)

# Self Test - Module 03

Answer, then check the Answers section.

## Questions

1. List the composition of the canonical specification package and indicate the type of each
   artifact in Archcore.

2. Which frontmatter fields are required in the `SPEC.md` header according to the `SPEC.tmpl.md`
   template?

3. What makes a clause normative? Give an example of a clause with a modal verb.

4. List the package status scale. What does the status `rejected` mean and where do they get into
   it?

5. How does `status` differ from `lifecycle` and why are both fields needed?

6. Name the types of connections `TRACE` and indicate the direction for at least `implements` and
   `verifies`.

7. What are an orphan requirement, an orphan implementation, and an orphan document?

8. What is blast radius and why is it considered before changing the requirement?

9. How to run a read-only traceability audit and what documentation roots are used by default? Does
   the report block merge?

10. The requirement `R-002` is present in the spec, but there is no coverage. What are the two
    legal ways out of this situation?

## Answers

1. Package: `SPEC.md` (`spec`), `PLAN.md` (`plan`), `DESIGN.md`/ADR (`adr`), `RESEARCH.md`
   (`research`), `EVIDENCE.md` (`evidence`), `TRACE` (`relations`). A package is a unit of
   management: one owner, one life cycle, one set of evidence.

2. The header (frontmatter) contains only `title` and `status` (Archcore MCP stores these); `id`,
   `lifecycle`, `owner`, `created`, `locus` are maintained in the `# Meta` section of the body.

3. A clause is normative if it contains a modal verb **MUST/SHOULD/MAY**, is verifiable and has an
   ID. Example: `## R-001` → “The system MUST convert email to lower case and trim spaces.”

4. Scale: `draft → review → approved → implemented → verified → superseded`. `rejected` is a
   deviation, you can get into it **from any state** (including from
   `approved`/`implemented`/`verified`).

5. `status` - rough scale of the Archcore instrument: `draft`/`accepted`/`rejected` (up to
   `approved` - `draft`, starting from `approved` - `accepted`, deviation - `rejected`).
   `lifecycle` — exact step (`review`/`implemented`/`verified`/`superseded`) in the `# Meta`
   section of the document body. Both are needed so that the exact scale does not depend on the
   capabilities of a particular host.

6. Types: `satisfies`, `refines`, `implements`, `verifies`, `derives-from`, `depends-on`,
   `mitigates`, `supersedes`. `implements` - code → requirement; `verifies` - test → requirement.
   The direction is always fixed, we write `A <type> B` (from source to target).

7. Orphan requirement - a requirement without `implements` and/or without `verifies`; orphan
   implementation - a significant code branch without `implements` (code outside the spec); orphan
   document - a document without incoming/outgoing connections.

8. Blast radius (impact analysis) - traversing the graph from a node along edges `implements`,
   `verifies`, `refines`, `derives-from` and collecting affected artifacts. Consider all affected
   artifacts to be within the scope of the change.

9. `python3 template/tools/sdd_audit.py --repo <path> --trace` (and `--metrics`, `--json`,
   `--docs-root`). Default roots: `.archcore`, `docs/spec`, `docs` (existing ones are taken). The
   report is **recommendatory** - merge itself does not block, but each orphan is closed or
   explained in the evidence bundle.

10. Or **close** orphan: add links `implements` and `verifies` for `R-002`; or **explicitly defer**
    the request with a reason and record it in the evidence bundle. You cannot leave orphan in
    silence.
