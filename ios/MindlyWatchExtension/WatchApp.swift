import SwiftUI

/// Minimal watchOS companion. Its job is to collect daily lifestyle-context
/// metrics and hand them to the paired iPhone over WatchConnectivity, which
/// assembles and uploads the daily export.
@main
struct MindlyWatchApp: App {
    @StateObject private var connectivity = WatchConnectivityManager.shared

    var body: some Scene {
        WindowGroup {
            WatchRootView()
                .environmentObject(connectivity)
                .onAppear { connectivity.activate() }
        }
    }
}

struct WatchRootView: View {
    @EnvironmentObject var connectivity: WatchConnectivityManager

    var body: some View {
        VStack(spacing: 8) {
            Image(systemName: "waveform.path.ecg")
                .font(.title2)
                .foregroundColor(.teal)
            Text("Mindly")
                .font(.headline)
            Text("Sharing lifestyle context")
                .font(.caption2)
                .foregroundColor(.secondary)
                .multilineTextAlignment(.center)
            if !connectivity.lastSent.isEmpty {
                Text("Last synced ✓")
                    .font(.caption2)
                    .foregroundColor(.green)
            }
        }
        .padding()
    }
}
