# Mindly Health Companion (iOS + watchOS scaffold)

This is a **Swift scaffold**, not a buildable Xcode project. It shows how an
Apple Watch / HealthKit companion would feed the platform's lifestyle-context
layer, and it produces JSON that matches the backend's
`POST /api/upload/healthkit` schema exactly.

## Files

**`MindlyHealthCompanion/`** (iPhone app)
- `Models.swift` — Codable structs matching the daily export schema + `ConsentState`.
- `HealthKitManager.swift` — per-modality authorization + daily export assembly (mock-backed).
- `MockHealthDataGenerator.swift` — deterministic mock data so the app works without a watch.
- `WatchConnectivityManager.swift` — receives metrics from the watch.
- `ConsentView.swift` — consent-first, per-data-type UI.
- `HealthDataExportView.swift` — preview + POST the daily payload to the backend.
- `ContentView.swift` — app entry + consent → export flow.

**`MindlyWatchExtension/`** (watchOS app)
- `WatchApp.swift` — minimal watch UI.
- `WatchConnectivityManager.swift` — gathers metrics and replies to the phone.

## Turning it into a real app

1. In Xcode: **File → New → Project → App** (iOS), add a **Watch App** target.
2. Add these files to the respective targets.
3. Enable the **HealthKit** capability on the iOS target; add
   `NSHealthShareUsageDescription` to `Info.plist`.
4. Set `useMockData = false` on `HealthKitManager` and implement the real
   `HKStatisticsQuery` reads outlined in the scaffold.
5. Point `backendBase` in `HealthDataExportView` at your running backend.

## Design intent

- **Consent-first, data-minimizing:** nothing is read from HealthKit until the
  guardian enables a specific data type.
- **Context, not diagnosis:** the export is explicitly framed as lifestyle
  context that helps *explain* behavioral variation — never as a clinical
  measure.
