**English** | [Русский](android.ru.md)

# Playbook: Android (Gradle / Kotlin)

Stack: Android apps and libraries in Kotlin/Java, Gradle wrapper.

## Build

```bash
./gradlew assembleDebug
./gradlew assembleRelease
```

## Test

```bash
./gradlew test                       # unit tests (JVM)
./gradlew connectedAndroidTest       # instrumented (needs emulator/device)
```

## Lint

```bash
./gradlew lint
./gradlew detekt        # if detekt is wired in
./gradlew ktlintCheck   # if ktlint is wired in
```

## Formatting

```bash
./gradlew spotlessCheck  # if spotless is wired in
```

## Notes

- Always use `./gradlew` (wrapper), not the system `gradle`.
- For flavor-/buildType-dependent tasks, specify the variant explicitly (`assembleProdDebug`).
- Proguard/R8 and signing — only when a release build is explicitly needed.
