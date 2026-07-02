"""Single source of truth for domains, event types, modalities, and mappings.

Every other module (mock data generator, fusion layer, analysis engine,
API routes) imports from here so that the vocabulary stays consistent
across the whole platform. The frontend mirrors these strings in
`frontend/types/index.ts`.

Language note: event types are deliberately named as *observations* or
*candidates* ("repetitive_movement_candidate", not "stimming detected").
Nothing in this file is a diagnostic label.
"""

# ---------------------------------------------------------------------------
# Adaptive-functioning domains (analysis vocabulary)
# ---------------------------------------------------------------------------

DOMAINS = [
    "communication",
    "socialization",
    "daily_living",
    "motor",
    "emotional_regulation",
    "lifestyle_context",
]

DOMAIN_LABELS = {
    "communication": "Communication",
    "socialization": "Socialization",
    "daily_living": "Daily Living",
    "motor": "Motor",
    "emotional_regulation": "Emotional Regulation",
    "lifestyle_context": "Lifestyle Context",
}

# ---------------------------------------------------------------------------
# Source modalities
# ---------------------------------------------------------------------------

MODALITIES = [
    "speech_to_text_llm",
    "audio_features",
    "pose_estimation",
    "hand_tracking",
    "gaze_face",
    "action_recognition",
    "apple_watch_healthkit",
    "manual_observation",
    "adaptive_assessment",
]

# ---------------------------------------------------------------------------
# Unified event taxonomy: event_type -> {domain, label}
# ---------------------------------------------------------------------------

EVENT_TYPES = {
    # communication (mostly speech_to_text_llm / audio_features)
    "initiated_conversation": {"domain": "communication", "label": "Initiated conversation"},
    "responded_to_question": {"domain": "communication", "label": "Responded to question"},
    "requested_help": {"domain": "communication", "label": "Requested help"},
    "maintained_topic": {"domain": "communication", "label": "Maintained topic"},
    "shifted_topic": {"domain": "communication", "label": "Shifted topic"},
    "expressive_language_marker": {"domain": "communication", "label": "Expressive language marker"},
    "long_response_latency": {"domain": "communication", "label": "Long response latency"},
    # socialization
    "social_greeting": {"domain": "socialization", "label": "Social greeting"},
    "peer_interaction": {"domain": "socialization", "label": "Peer interaction"},
    "joined_play": {"domain": "socialization", "label": "Joined play"},
    "declined_join_play": {"domain": "socialization", "label": "Watched but did not join play"},
    "joint_attention_candidate": {"domain": "socialization", "label": "Joint attention candidate"},
    "coping_strategy_observed": {"domain": "socialization", "label": "Coping strategy observed"},
    # daily living
    "routine_completion": {"domain": "daily_living", "label": "Routine completed"},
    "morning_routine_difficulty": {"domain": "daily_living", "label": "Morning routine difficulty"},
    "daily_living_skill_evidence": {"domain": "daily_living", "label": "Daily living skill evidence"},
    "meal_note": {"domain": "daily_living", "label": "Meal note"},
    "hydration_note": {"domain": "daily_living", "label": "Hydration note"},
    "hygiene_note": {"domain": "daily_living", "label": "Hygiene note"},
    # motor
    "repetitive_movement_candidate": {"domain": "motor", "label": "Repetitive movement candidate (body)"},
    "repetitive_hand_movement_candidate": {"domain": "motor", "label": "Repetitive hand movement candidate"},
    "fine_motor_activity": {"domain": "motor", "label": "Fine motor activity"},
    "gross_motor_activity": {"domain": "motor", "label": "Gross motor activity"},
    "motor_restlessness": {"domain": "motor", "label": "Motor restlessness proxy"},
    "posture_change": {"domain": "motor", "label": "Posture change"},
    "activity_label": {"domain": "motor", "label": "Activity label"},
    # emotional regulation
    "expressed_frustration": {"domain": "emotional_regulation", "label": "Expressed frustration"},
    "asked_for_break": {"domain": "emotional_regulation", "label": "Asked for a break"},
    "transition_difficulty": {"domain": "emotional_regulation", "label": "Transition difficulty"},
    "dysregulation_report": {"domain": "emotional_regulation", "label": "Dysregulation report"},
    "calming_strategy_used": {"domain": "emotional_regulation", "label": "Calming strategy used"},
    # lifestyle context (derived from HealthKit-style data; context only)
    "short_sleep": {"domain": "lifestyle_context", "label": "Short sleep vs baseline"},
    "irregular_wake_time": {"domain": "lifestyle_context", "label": "Irregular wake time"},
    "low_activity_day": {"domain": "lifestyle_context", "label": "Low activity vs baseline"},
    "elevated_hr_period": {"domain": "lifestyle_context", "label": "Elevated heart-rate periods"},
    "routine_disruption": {"domain": "lifestyle_context", "label": "Routine consistency drop"},
    "consistent_routine_day": {"domain": "lifestyle_context", "label": "Consistent routine day"},
}

DOMAIN_MAP = {d: [t for t, m in EVENT_TYPES.items() if m["domain"] == d] for d in DOMAINS}

# Activity labels emitted by the action-recognition module (event value strings)
ACTIVITY_LABELS = [
    "seated",
    "walking",
    "writing",
    "playing",
    "off-task movement",
    "transition",
    "repetitive movement candidate",
]

# ---------------------------------------------------------------------------
# Review statuses (human-in-the-loop)
# ---------------------------------------------------------------------------

REVIEW_STATUSES = ["pending", "approved", "rejected", "context_only"]

# ---------------------------------------------------------------------------
# Manual observation categories -> domain + (optional) fused event type
# ---------------------------------------------------------------------------

OBSERVATION_CATEGORIES = {
    "transition_difficulty": {"domain": "emotional_regulation", "event_type": "transition_difficulty"},
    "dysregulation_report": {"domain": "emotional_regulation", "event_type": "dysregulation_report"},
    "calming_strategy": {"domain": "emotional_regulation", "event_type": "calming_strategy_used"},
    "routine_note": {"domain": "daily_living", "event_type": "routine_completion"},
    "morning_routine_difficulty": {"domain": "daily_living", "event_type": "morning_routine_difficulty"},
    "sleep_note": {"domain": "lifestyle_context", "event_type": None},
    "medication_change": {"domain": "lifestyle_context", "event_type": None},
    "absence": {"domain": "lifestyle_context", "event_type": None},
    "hydration": {"domain": "daily_living", "event_type": "hydration_note"},
    "screen_time": {"domain": "lifestyle_context", "event_type": None},
    "mood_context": {"domain": "emotional_regulation", "event_type": None},
    "play_note": {"domain": "socialization", "event_type": "declined_join_play"},
    "communication_note": {"domain": "communication", "event_type": None},
    "motor_note": {"domain": "motor", "event_type": None},
    "positive_note": {"domain": "socialization", "event_type": None},
}

OBSERVER_ROLES = ["parent", "provider", "teacher", "school_staff"]

# ---------------------------------------------------------------------------
# Mock adaptive-behavior assessment structure (non-proprietary anchor).
# Inspired by common adaptive-functioning domain structures; NOT Vineland-3
# content, item wording, norms, or scoring rules.
# ---------------------------------------------------------------------------

ASSESSMENT_DOMAINS = ["communication", "daily_living", "socialization", "motor_skills"]

ASSESSMENT_SUBDOMAINS = {
    "communication": ["receptive", "expressive", "written"],
    "daily_living": ["personal", "domestic", "community"],
    "socialization": ["interpersonal_relationships", "play_and_leisure", "coping_skills"],
    "motor_skills": ["gross_motor", "fine_motor"],
}

SUBDOMAIN_LABELS = {
    "receptive": "Receptive communication",
    "expressive": "Expressive communication",
    "written": "Written communication",
    "personal": "Personal routines",
    "domestic": "Domestic routines",
    "community": "Community functioning",
    "interpersonal_relationships": "Interpersonal relationships",
    "play_and_leisure": "Play and leisure",
    "coping_skills": "Coping skills",
    "gross_motor": "Gross motor",
    "fine_motor": "Fine motor",
}

MALADAPTIVE_KEYS = ["internalizing_concerns", "externalizing_concerns", "regulation_concerns"]
MALADAPTIVE_LEVELS = ["not_noted", "monitor", "elevated"]

# Map assessment domains -> analysis domains (motor_skills vs motor naming)
ASSESSMENT_TO_ANALYSIS_DOMAIN = {
    "communication": "communication",
    "daily_living": "daily_living",
    "socialization": "socialization",
    "motor_skills": "motor",
}

# ---------------------------------------------------------------------------
# Cautious-language snippets reused across generated narratives
# ---------------------------------------------------------------------------

STANDARD_LIMITATIONS = [
    "Correlation does not imply causation",
    "Demo data only — synthetic students, not real children",
    "Requires provider review before any action",
    "Wearable and video-derived data may be incomplete or noisy",
    "Not a diagnostic finding",
]

NOT_DIAGNOSTIC_NOTE = (
    "This is a behavioral-pattern signal for human review. It is not a diagnosis, "
    "does not replace standardized assessment, and requires clinician interpretation."
)
