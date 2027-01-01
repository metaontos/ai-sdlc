# algoinsight profile

This section adds the context of the bricks/prediction/engine family to the shared core.
It does not replace the base approval gates, the specification package, evidence, context
compilation, or convergence.

## Documentation and terms

- Locus of existing documentation: `docs/README.md` → `docs/spec/<slug>/README.md`.
  Edit it as-is, without duplicating the requirements of new `.archcore/` packages.
- `docs/glossary.md` — terms and literals.
- `graphify-out/graph.json` — the structural map of the code, if built.

## Repository boundaries

- `bricks` — reusable components.
- `prediction` — research and backtesting.
- `engine` — execution and integration.

For a task that touches several repositories, add `topology=multi-module`
to the scope declaration and explicitly list the changes and checks of each repository.

## Additional tools

The profile requests a project installation of Graphify; the platform is set by the chosen adapter,
not by the profile. The absence of Graphify does not cancel the shared process and the mandatory checks.
