**English** | [Русский](node.ru.md)

# Playbook: Node / TypeScript

Stack: JS/TS apps, libraries, mini-apps, frontend.
Package manager — by lockfile: `pnpm-lock.yaml` → pnpm, `package-lock.json` → npm,
`yarn.lock` → yarn.

## Install

```bash
pnpm install --frozen-lockfile   # pnpm (monorepo: pnpm-workspace.yaml)
npm ci                           # npm
```

## Test

```bash
pnpm test
pnpm -r test                     # in all workspace packages
```

## Lint

```bash
pnpm run lint                    # if the script is declared
pnpm exec eslint .
```

## Typecheck

```bash
pnpm exec tsc --noEmit
```

## Build

```bash
pnpm run build
pnpm -r build
```

## Notes

- Look for scripts in `package.json` → `scripts`; don't make up missing ones.
- In a monorepo, first determine the workspace packages (`pnpm-workspace.yaml`, `packages/`).
