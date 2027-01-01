**English** | [Русский](kotlin-jvm.ru.md)

# Playbook: Kotlin / JVM (Gradle / Maven)

Stack: JVM backends and services (Kotlin/Java, Spring Boot, Ktor) on Gradle or Maven.

## Gradle

```bash
./gradlew build
./gradlew test
./gradlew test --tests "*SomeTest"
./gradlew bootRun        # Spring Boot
./gradlew check          # tests + static checks, if configured
```

## Maven

```bash
./mvnw verify            # compile + test + checks
./mvnw test
./mvnw spring-boot:run
```

## Static checks

```bash
./gradlew detekt ktlintCheck   # Kotlin
./mvnw -q spotbugs:check       # Java (if configured)
```

## Notes

- Use the wrapper (`./gradlew`, `./mvnw`) — the toolchain version is pinned in the project.
- Java toolchain: if the project declares a JDK — install the matching version, don't substitute it.
- Integration tests (Testcontainers/DB) may require Docker — report if it's unavailable.
