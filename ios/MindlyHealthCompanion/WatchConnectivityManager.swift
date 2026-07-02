import Foundation
#if canImport(WatchConnectivity)
import WatchConnectivity
#endif

/// iOS-side WatchConnectivity manager: receives context/metrics forwarded
/// from the watch extension and makes them available to the export flow.
///
/// Scaffold — the session wiring is standard; message payloads are plain
/// dictionaries that map onto the `HealthDailyExport` blocks.
final class WatchConnectivityManager: NSObject, ObservableObject {

    static let shared = WatchConnectivityManager()

    @Published var reachable = false
    @Published var lastMessage: [String: Any] = [:]

    #if canImport(WatchConnectivity)
    private let session: WCSession? = WCSession.isSupported() ? WCSession.default : nil

    func activate() {
        guard let session else { return }
        session.delegate = self
        session.activate()
    }

    /// Ask the watch to push its latest daily metrics.
    func requestLatestMetrics() {
        guard let session, session.isReachable else { return }
        session.sendMessage(["type": "request_metrics"], replyHandler: { [weak self] reply in
            DispatchQueue.main.async { self?.lastMessage = reply }
        }, errorHandler: nil)
    }
    #else
    func activate() {}
    func requestLatestMetrics() {}
    #endif
}

#if canImport(WatchConnectivity)
extension WatchConnectivityManager: WCSessionDelegate {
    func session(_ session: WCSession, activationDidCompleteWith state: WCSessionActivationState,
                 error: Error?) {
        DispatchQueue.main.async { self.reachable = session.isReachable }
    }

    func sessionReachabilityDidChange(_ session: WCSession) {
        DispatchQueue.main.async { self.reachable = session.isReachable }
    }

    func session(_ session: WCSession, didReceiveMessage message: [String: Any]) {
        DispatchQueue.main.async { self.lastMessage = message }
    }

    // Required stubs on iOS.
    func sessionDidBecomeInactive(_ session: WCSession) {}
    func sessionDidDeactivate(_ session: WCSession) { session.activate() }
}
#endif
