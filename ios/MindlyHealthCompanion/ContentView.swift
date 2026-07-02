import SwiftUI

/// App entry point + root flow: consent → export.
@main
struct MindlyHealthCompanionApp: App {
    var body: some Scene {
        WindowGroup { ContentView() }
    }
}

struct ContentView: View {
    @StateObject private var healthKit = HealthKitManager()
    @StateObject private var watch = WatchConnectivityManager.shared
    @State private var consent = ConsentState()
    @State private var consented = false

    /// In production this maps to the enrolled student; hard-coded for the demo.
    private let studentId = "demo_student_001"

    var body: some View {
        Group {
            if consented {
                HealthDataExportView(studentId: studentId, consent: $consent, healthKit: healthKit)
            } else {
                ConsentView(consent: $consent, healthKit: healthKit) {
                    consented = true
                }
            }
        }
        .onAppear { watch.activate() }
    }
}
