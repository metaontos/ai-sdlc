**English** | [Русский](ios.ru.md)

# Playbook: iOS (Swift / Xcode)

Stack: iOS apps (Swift, SwiftUI/UIKit), Swift Packages.

## Determining the target

```bash
xcodebuild -list -project <App>.xcodeproj    # or -workspace <App>.xcworkspace
```

Always pin down **scheme** and **destination** explicitly (fail-first: you must not guess).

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
swiftlint            # if configured
swiftformat --lint . # if configured
```

## Notes

- If the project uses CocoaPods/SwiftPM dependencies — resolve dependencies first
  (`pod install` / resolve packages).
- Logs and test results go to `*.xcresult`; for CI use `xcpretty` (optional).
- Don't hardcode the simulator name into code; pick an available one via `xcrun simctl list`.
