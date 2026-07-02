import Foundation

/// Deterministic mock HealthKit data so the companion app (and the whole
/// platform) works without a paired Apple Watch. Mirrors the Python mock
/// generator in `backend/app/services/healthkit/mock_generator.py`.
enum MockHealthDataGenerator {

    private static let df: DateFormatter = {
        let f = DateFormatter()
        f.dateFormat = "yyyy-MM-dd"
        f.locale = Locale(identifier: "en_US_POSIX")
        return f
    }()

    private static let iso: ISO8601DateFormatter = ISO8601DateFormatter()

    /// A small seeded PRNG for reproducible values.
    private struct SeededGenerator: RandomNumberGenerator {
        var state: UInt64
        init(seed: UInt64) { state = seed == 0 ? 0x9E3779B97F4A7C15 : seed }
        mutating func next() -> UInt64 {
            state ^= state << 13
            state ^= state >> 7
            state ^= state << 17
            return state
        }
    }

    static func day(studentId: String, date: Date, consent: ConsentState) -> HealthDailyExport {
        let dayString = df.string(from: date)
        var rng = SeededGenerator(seed: UInt64(abs((studentId + dayString).hashValue)))

        func rand(_ lo: Double, _ hi: Double) -> Double { Double.random(in: lo...hi, using: &rng) }

        let sleepHours = consent.sleep ? (rand(6.0, 9.0) * 10).rounded() / 10 : 0
        let sleep = SleepBlock(
            durationHours: sleepHours,
            bedtime: consent.sleep ? "22:\(Int(rand(0, 59)))" : "",
            wakeTime: consent.sleep ? "06:\(Int(rand(10, 59)))" : "",
            sleepConsistencyScore: consent.sleep ? (rand(0.4, 0.95) * 100).rounded() / 100 : 0
        )
        let activity = ActivityBlock(
            steps: consent.activity ? Int(rand(3000, 9000)) : 0,
            exerciseMinutes: consent.activity ? Int(rand(10, 45)) : 0,
            activeEnergyKcal: consent.activity ? Int(rand(120, 400)) : 0
        )
        let heart = HeartBlock(
            restingHr: consent.heartRate ? Int(rand(72, 90)) : 0,
            avgHr: consent.heartRate ? Int(rand(88, 105)) : 0,
            hrvSdnn: consent.hrv ? (rand(30, 55) * 10).rounded() / 10 : nil,
            elevatedHrPeriods: consent.heartRate ? Int(rand(0, 4)) : 0
        )
        let routine = RoutineBlock(
            routineConsistencyScore: consent.routine ? (rand(0.5, 0.9) * 100).rounded() / 100 : 0
        )
        let metadata = MetadataBlock(
            source: "MockHealthDataGenerator",
            consentVerified: consent.anyGranted,
            generatedAt: iso.string(from: Date())
        )
        return HealthDailyExport(studentId: studentId, date: dayString, sleep: sleep,
                                 activity: activity, heart: heart, routine: routine, metadata: metadata)
    }

    /// Generate a series of days ending today.
    static func series(studentId: String, days: Int, consent: ConsentState) -> [HealthDailyExport] {
        let cal = Calendar.current
        return (0..<days).reversed().compactMap { offset in
            guard let d = cal.date(byAdding: .day, value: -offset, to: Date()) else { return nil }
            return day(studentId: studentId, date: d, consent: consent)
        }
    }
}
