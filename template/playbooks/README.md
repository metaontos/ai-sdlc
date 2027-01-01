**English** | [Русский](README.ru.md)

# Playbooks — verification commands by stack

Cheat sheets for the agent and operator: how to run **test / lint / build / typecheck**
for a typical stack. Use them as a source of commands for review and CI gates.

## Rules

- First determine the project's stack(s) by marker files.
- In a monorepo, run commands from the root of the corresponding module.
- No "silent" defaults: if a command depends on scheme / board / flavor / destination —
  determine the value **explicitly** and state it in the report.
- Don't invent commands: if the marker isn't found — report that the stack is undetermined.

## Stack map

| Stack | Marker files | Playbook |
|---|---|---|
| Python | `pyproject.toml`, `requirements.txt`, `uv.lock` | [python.md](python.md) |
| Node / TypeScript | `package.json`, `pnpm-lock.yaml`, `tsconfig.json` | [node.md](node.md) |
| iOS (Swift) | `*.xcodeproj`, `*.xcworkspace`, `Package.swift` | [ios.md](ios.md) |
| Android | `gradlew` + `AndroidManifest.xml` | [android.md](android.md) |
| Kotlin / JVM | `build.gradle.kts` / `pom.xml` (backend, Spring) | [kotlin-jvm.md](kotlin-jvm.md) |
| Web (browser platform) | `index.html`, `manifest.webmanifest`, service worker | [web.md](web.md) |

Polyglot monorepo: apply several playbooks, each in its own subdirectory.
