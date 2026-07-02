import Foundation

/// Codable models for the daily HealthKit export payload.
///
/// This shape matches exactly what the backend's HealthKit parser expects
/// (`backend/app/services/healthkit/parser.py`) and what the mock generator
/// produces, so an export from this app can be POSTed straight to
/// `POST /api/upload/healthkit`.

struct HealthDailyExport: Codable {
    let studentId: String
    let date: String            // "yyyy-MM-dd"
    let sleep: SleepBlock
    let activity: ActivityBlock
    let heart: HeartBlock
    let routine: RoutineBlock
    let metadata: MetadataBlock

    enum CodingKeys: String, CodingKey {
        case studentId = "student_id"
        case date, sleep, activity, heart, routine, metadata
    }
}

struct SleepBlock: Codable {
    let durationHours: Double
    let bedtime: String         // "23:20"
    let wakeTime: String        // "06:45"
    let sleepConsistencyScore: Double

    enum CodingKeys: String, CodingKey {
        case durationHours = "duration_hours"
        case bedtime
        case wakeTime = "wake_time"
        case sleepConsistencyScore = "sleep_consistency_score"
    }
}

struct ActivityBlock: Codable {
    let steps: Int
    let exerciseMinutes: Int
    let activeEnergyKcal: Int

    enum CodingKeys: String, CodingKey {
        case steps
        case exerciseMinutes = "exercise_minutes"
        case activeEnergyKcal = "active_energy_kcal"
    }
}

struct HeartBlock: Codable {
    let restingHr: Int
    let avgHr: Int
    let hrvSdnn: Double?
    let elevatedHrPeriods: Int

    enum CodingKeys: String, CodingKey {
        case restingHr = "resting_hr"
        case avgHr = "avg_hr"
        case hrvSdnn = "hrv_sdnn"
        case elevatedHrPeriods = "elevated_hr_periods"
    }
}

struct RoutineBlock: Codable {
    let routineConsistencyScore: Double

    enum CodingKeys: String, CodingKey {
        case routineConsistencyScore = "routine_consistency_score"
    }
}

struct MetadataBlock: Codable {
    let source: String
    let consentVerified: Bool
    let generatedAt: String

    enum CodingKeys: String, CodingKey {
        case source
        case consentVerified = "consent_verified"
        case generatedAt = "generated_at"
    }
}

/// Per-modality consent state. Nothing is collected until the guardian
/// grants consent for that specific data type.
struct ConsentState: Codable {
    var sleep = false
    var activity = false
    var heartRate = false
    var hrv = false
    var routine = false

    var anyGranted: Bool { sleep || activity || heartRate || hrv || routine }
}
