import Foundation
#if canImport(HealthKit)
import HealthKit
#endif

/// Reads the HealthKit data types the platform uses as lifestyle context,
/// and assembles a `HealthDailyExport` for a given day.
///
/// Scaffold: the HealthKit query bodies are outlined but intentionally
/// conservative. In the demo, `MockHealthDataGenerator` provides equivalent
/// data so the whole platform works without a paired Apple Watch. Toggle with
/// `useMockData`.
final class HealthKitManager: ObservableObject {

    @Published var isAuthorized = false
    @Published var lastError: String?

    /// When true (default in the prototype), export uses the mock generator.
    var useMockData = true

    #if canImport(HealthKit)
    private let store = HKHealthStore()

    /// The read types requested — gated by per-modality consent.
    private func readTypes(for consent: ConsentState) -> Set<HKObjectType> {
        var types = Set<HKObjectType>()
        if consent.sleep, let t = HKObjectType.categoryType(forIdentifier: .sleepAnalysis) { types.insert(t) }
        if consent.activity {
            if let t = HKObjectType.quantityType(forIdentifier: .stepCount) { types.insert(t) }
            if let t = HKObjectType.quantityType(forIdentifier: .appleExerciseTime) { types.insert(t) }
            if let t = HKObjectType.quantityType(forIdentifier: .activeEnergyBurned) { types.insert(t) }
            if let t = HKObjectType.quantityType(forIdentifier: .appleStandTime) { types.insert(t) }
        }
        if consent.heartRate {
            if let t = HKObjectType.quantityType(forIdentifier: .heartRate) { types.insert(t) }
            if let t = HKObjectType.quantityType(forIdentifier: .restingHeartRate) { types.insert(t) }
        }
        if consent.hrv, let t = HKObjectType.quantityType(forIdentifier: .heartRateVariabilitySDNN) {
            types.insert(t)
        }
        return types
    }
    #endif

    /// Request authorization for exactly the consented data types.
    func requestAuthorization(consent: ConsentState, completion: @escaping (Bool) -> Void) {
        #if canImport(HealthKit)
        guard HKHealthStore.isHealthDataAvailable() else {
            self.lastError = "HealthKit is not available on this device."
            completion(false)
            return
        }
        store.requestAuthorization(toShare: nil, read: readTypes(for: consent)) { [weak self] ok, err in
            DispatchQueue.main.async {
                self?.isAuthorized = ok
                self?.lastError = err?.localizedDescription
                completion(ok)
            }
        }
        #else
        self.isAuthorized = true
        completion(true)
        #endif
    }

    /// Build the daily export for `date`. Uses mock data unless real HealthKit
    /// reads are wired up and `useMockData` is false.
    func buildDailyExport(studentId: String, date: Date, consent: ConsentState,
                          completion: @escaping (HealthDailyExport?) -> Void) {
        if useMockData {
            completion(MockHealthDataGenerator.day(studentId: studentId, date: date, consent: consent))
            return
        }
        #if canImport(HealthKit)
        // A production implementation would fan out HKStatisticsQuery /
        // HKSampleQuery per consented type for [startOfDay, endOfDay], then
        // assemble the blocks below. Left as a scaffold; falls back to mock.
        completion(MockHealthDataGenerator.day(studentId: studentId, date: date, consent: consent))
        #else
        completion(MockHealthDataGenerator.day(studentId: studentId, date: date, consent: consent))
        #endif
    }
}
