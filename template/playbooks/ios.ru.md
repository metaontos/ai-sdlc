[English](ios.md) | **Русский**

# Playbook: iOS (Swift / Xcode)

Стек: iOS-приложения (Swift, SwiftUI/UIKit), Swift Packages.

## Определение цели

```bash
xcodebuild -list -project <App>.xcodeproj    # либо -workspace <App>.xcworkspace
```

Обязательно зафиксируй **scheme** и **destination** явно (fail-first: нельзя угадывать).

## Build

```bash
xcodebuild build \
  -scheme <Scheme> \
  -destination 'platform=iOS Simulator,name=iPhone 15' \
  -configuration Debug
```

## Test

```bash
xcodebuild test \
  -scheme <Scheme> \
  -destination 'platform=iOS Simulator,name=iPhone 15'
```

## Swift Package (SPM)

```bash
swift build
swift test
```

## Lint

```bash
swiftlint            # если настроен
swiftformat --lint . # если настроен
```

## Заметки

- Если проект использует CocoaPods/SwiftPM-зависимости — сначала зависимости
  (`pod install` / resolve packages).
- Логи и результат тестов — в `*.xcresult`; для CI используй `xcpretty` (опц.).
- Не хардкодь имя симулятора в код; выбирай доступный через `xcrun simctl list`.
