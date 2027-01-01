[English](android.md) | **Русский**

# Playbook: Android (Gradle / Kotlin)

Стек: Android-приложения и библиотеки на Kotlin/Java, Gradle wrapper.

## Build

```bash
./gradlew assembleDebug
./gradlew assembleRelease
```

## Test

```bash
./gradlew test                       # unit-тесты (JVM)
./gradlew connectedAndroidTest       # instrumented (нужен эмулятор/устройство)
```

## Lint

```bash
./gradlew lint
./gradlew detekt        # если подключён detekt
./gradlew ktlintCheck   # если подключён ktlint
```

## Форматирование

```bash
./gradlew spotlessCheck  # если подключён spotless
```

## Заметки

- Всегда используй `./gradlew` (wrapper), а не системный `gradle`.
- Для flavor-/buildType-зависимых задач указывай вариант явно (`assembleProdDebug`).
- Proguard/R8 и подпись — только при явной необходимости release-сборки.
