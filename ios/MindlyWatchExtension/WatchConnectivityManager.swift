import Foundation
#if canImport(WatchConnectivity)
import WatchConnectivity
#endif

/// watchOS-side WatchConnectivity manager: gathers the day's metrics (from
/// HealthKit on the watch, or mock values) and replies to the phone's
/// `request_metrics` messages.
final class WatchConnectivityManager: NSObject, ObservableObject {

    static let shared = WatchConnectivityManager()

    @Published var lastSent: [String: Any] = [:]

    #if canImport(WatchConnectivity)
    private let session: WCSession? = WCSession.isSupported() ? WCSession.default : nil

    func activate() {
        guard let session else { return }
        session.delegate = self
        session.activate()
    }

    /// Build a compact metrics dictionary for the phone. Mirrors the block
    /// structure of `HealthDailyExport`; the phone assembles the full payload.
    private func currentMetrics() -> [String: Any] {
        // Scaffold: replace with real HKStatisticsQuery reads on watchOS.
        return [
            "sleep_duration_hours": 7.4,
            "steps": 5200,
            "exercise_minutes": 22,
            "resting_hr": 78,
            "avg_hr": 94,
            "hrv_sdnn": 44.0,
            "elevated_hr_periods": 2,
            "routine_consistency_score": 0.66,
        ]
    }
    #else
    func activate() {}
    #endif
}

#if canImport(WatchConnectivity)
extension WatchConnectivityManager: WCSessionDelegate {
    func session(_ session: WCSession, activationDidCompleteWith state: WCSessionActivationState,
                 error: Error?) {}

    func session(_ session: WCSession, didReceiveMessage message: [String: Any],
                 replyHandler: @escaping ([String: Any]) -> Void) {
        if (message["type"] as? String) == "request_metrics" {
            let metrics = currentMetrics()
            DispatchQueue.main.async { self.lastSent = metrics }
            replyHandler(metrics)
        } else {
            replyHandler([:])
        }
    }
}
#endif
