[English](node.md) | **Русский**

# Playbook: Node / TypeScript

Стек: JS/TS приложения, библиотеки, mini-apps, фронтенд.
Менеджер пакетов — по lock-файлу: `pnpm-lock.yaml` → pnpm, `package-lock.json` → npm,
`yarn.lock` → yarn.

## Install

```bash
pnpm install --frozen-lockfile   # pnpm (монорепо: pnpm-workspace.yaml)
npm ci                           # npm
```

## Test

```bash
pnpm test
pnpm -r test                     # во всех workspace-пакетах
```

## Lint

```bash
pnpm run lint                    # если объявлен скрипт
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

## Заметки

- Скрипты ищи в `package.json` → `scripts`; не додумывай отсутствующие.
- В монорепо сначала определи workspace-пакеты (`pnpm-workspace.yaml`, `packages/`).
