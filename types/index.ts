// Shared types mirroring the backend taxonomy and API responses.
// Kept intentionally light — many endpoints return computed dicts.

export type Domain =
  | "communication"
  | "socialization"
  | "daily_living"
  | "motor"
  | "emotional_regulation"
  | "lifestyle_context";

export const DOMAIN_LABELS: Record<string, string> = {
  communication: "Communication",
  socialization: "Socialization",
  daily_living: "Daily Living",
  motor: "Motor",
  emotional_regulation: "Emotional Regulation",
  lifestyle_context: "Lifestyle Context",
};

export const DOMAIN_COLORS: Record<string, string> = {
  communication: "#4f46e5",
  socialization: "#0d9488",
  daily_living: "#d97706",
  motor: "#db2777",
  emotional_regulation: "#dc2626",
  lifestyle_context: "#0891b2",
};

export const MODALITY_LABELS: Record<string, string> = {
  speech_to_text_llm: "Speech + LLM",
  audio_features: "Audio",
  pose_estimation: "Pose",
  hand_tracking: "Hands",
  gaze_face: "Gaze/Face",
  action_recognition: "Activity",
  apple_watch_healthkit: "Apple Watch",
  manual_observation: "Manual note",
  adaptive_assessment: "Assessment",
};

export interface Student {
  student_id: string;
  name: string;
  age: number;
  grade: string;
  profile_summary: string;
  focus_areas: string[];
  goals: Goal[];
  consent: Record<string, boolean | string>;
  composite_score?: number | null;
  domain_scores?: Record<string, number>;
}

export interface Goal {
  goal_id: string;
  domain: string;
  text: string;
  status: string;
}

export interface BehavioralEvent {
  event_id: string;
  student_id: string;
  timestamp: string;
  date: string;
  domain: string;
  event_type: string;
  source_modality: string;
  value: string;
  confidence: number;
  evidence: string;
  review_status: string;
  reviewer_note: string;
  session_id?: string | null;
  extra: Record<string, any>;
}

export interface Insight {
  insight_id: string;
  student_id: string | null;
  title: string;
  summary: string;
  domains: string[];
  data_sources: string[];
  date_range: { start?: string; end?: string };
  analysis_type: string;
  confidence: "low" | "moderate" | "high" | string;
  evidence: { date: string; signal: string }[];
  statistics: Record<string, any>;
  limitations: string[];
  recommended_review_action: string;
  review_status: string;
  reviewer_note: string;
}

export interface TimelineItem {
  kind: string;
  timestamp: string;
  date: string;
  domain: string;
  modality: string;
  label: string;
  value: string;
  confidence: number;
  evidence: string;
  review_status: string;
  id: string;
}

export interface Correlation {
  x: string;
  y: string;
  description: string;
  pearson_r: number;
  spearman_rho: number;
  n_days: number;
  strength: string;
  direction: string;
  caution: string;
}

export interface LaggedResult {
  description?: string;
  lag_days: number;
  n_days_after_cause: number;
  n_days_otherwise: number;
  effect_days_after_cause: number;
  effect_days_otherwise: number;
  rate_after_cause: number;
  rate_otherwise: number;
  rate_ratio: number | null;
  co_occurrence_dates: string[];
  caution: string;
}

export interface HealthDay {
  student_id: string;
  date: string;
  sleep: { duration_hours: number; bedtime: string; wake_time: string; sleep_consistency_score: number };
  activity: { steps: number; exercise_minutes: number; active_energy_kcal: number };
  heart: { resting_hr: number; avg_hr: number; hrv_sdnn: number | null; elevated_hr_periods: number };
  routine: { routine_consistency_score: number };
  metadata: Record<string, any>;
}
