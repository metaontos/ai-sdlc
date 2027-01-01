[English](README.md) | **Русский**

# Playbooks — команды проверки по стекам

Шпаргалки для агента и оператора: как запускать **test / lint / build / typecheck**
для типового стека. Используй их как источник команд для review- и CI-гейтов.

## Правила

- Сначала определи стек(и) проекта по файлам-маркерам.
- В монорепо запускай команды из корня соответствующего модуля.
- Никаких «тихих» дефолтов: если команда зависит от scheme / board / flavor / destination —
  определи значение **явно** и укажи его в отчёте.
- Не выдумывай команды: если маркер не найден — сообщи, что стек не определён.

## Карта стеков

| Стек | Файлы-маркеры | Playbook |
|---|---|---|
| Python | `pyproject.toml`, `requirements.txt`, `uv.lock` | [python.md](python.md) |
| Node / TypeScript | `package.json`, `pnpm-lock.yaml`, `tsconfig.json` | [node.md](node.md) |
| iOS (Swift) | `*.xcodeproj`, `*.xcworkspace`, `Package.swift` | [ios.md](ios.md) |
| Android | `gradlew` + `AndroidManifest.xml` | [android.md](android.md) |
| Kotlin / JVM | `build.gradle.kts` / `pom.xml` (backend, Spring) | [kotlin-jvm.md](kotlin-jvm.md) |
| Web (браузерная платформа) | `index.html`, `manifest.webmanifest`, сервис-воркер | [web.md](web.md) |

Полиглот-монорепо: применяй несколько playbooks, каждый — в своём подкаталоге.
