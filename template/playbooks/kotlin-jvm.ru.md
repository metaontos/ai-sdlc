[English](kotlin-jvm.md) | **Русский**

# Playbook: Kotlin / JVM (Gradle / Maven)

Стек: JVM-бэкенды и сервисы (Kotlin/Java, Spring Boot, Ktor) на Gradle или Maven.

## Gradle

```bash
./gradlew build
./gradlew test
./gradlew test --tests "*SomeTest"
./gradlew bootRun        # Spring Boot
./gradlew check          # тесты + статические проверки, если настроено
```

## Maven

```bash
./mvnw verify            # compile + test + проверки
./mvnw test
./mvnw spring-boot:run
```

## Статические проверки

```bash
./gradlew detekt ktlintCheck   # Kotlin
./mvnw -q spotbugs:check       # Java (если настроено)
```

## Заметки

- Используй wrapper (`./gradlew`, `./mvnw`) — версия тулчейна зафиксирована в проекте.
- Java toolchain: если проект объявляет JDK — поставь соответствующую версию, не подменяй.
- Интеграционные тесты (Testcontainers/БД) могут требовать Docker — сообщи, если он недоступен.
