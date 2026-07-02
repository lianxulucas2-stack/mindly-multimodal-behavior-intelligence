"""Per-student demo profiles.

Each profile drives the whole synthetic pipeline for one student:
wearable characteristics, transcript behavior weights, video/audio biases,
manual-note tendencies, and the mock adaptive-assessment scores. The
profiles are designed so that the analysis engine surfaces the intended,
documented patterns for each student (see docs/validation_plan.md).

Assessment scores use a standard-score-like scale where ~100 is average
and lower indicates greater support need (non-proprietary; illustrative).
Subdomain scores use a small scaled-score-like range (~1-15, ~10 average).
"""

STUDENTS = [
    {
        "student_id": "demo_student_001",
        "name": "Amir R.",
        "age": 8,
        "grade": "3rd",
        "focus": "communication",
        "profile_summary": (
            "Demo student with a relative communication profile of interest: fewer independent "
            "conversation initiations and longer response latency in session data."
        ),
        "health": {
            "sleep_mean": 8.0, "sleep_sd": 0.5, "bedtime_base_min": 60, "bedtime_sd_min": 25,
            "routine_mean": 0.75, "routine_sd": 0.07, "steps_mean": 6000, "steps_sd": 1400,
            "exercise_mean": 25, "exercise_sd": 9, "resting_hr": 82, "hrv_mean": 45,
            "elevated_hr_lambda": 1.1, "elevated_hr_low_sleep_bonus": 0.7,
        },
        "behavior_weights": {
            "initiate": 1, "respond": 3, "greet": 1, "peer": 2, "join_play": 1, "decline_play": 1,
            "help": 2, "frustration": 1, "break": 1, "transition_resist": 1, "daily_living": 1,
            "coping": 1, "topic_maintain": 2, "expressive": 1,
        },
        "audio_turn_gap": (2.8, 4.6),        # high latency (seconds)
        "video_bias": {"repetitive_hand": 0.15, "repetitive_body": 0.2, "fine_motor": 0.7},
        "notes_bias": {"transition": 0.15, "dysregulation": 0.1, "communication": 0.4},
        "assessment": {
            "domain_scores": {"communication": 78, "daily_living": 92, "socialization": 90, "motor_skills": 96},
            "subdomain_scores": {
                "receptive": 10, "expressive": 8, "written": 9,
                "personal": 12, "domestic": 11, "community": 12,
                "interpersonal_relationships": 11, "play_and_leisure": 12, "coping_skills": 11,
                "gross_motor": 13, "fine_motor": 12,
            },
            "maladaptive_notes": {"internalizing_concerns": "monitor", "externalizing_concerns": "not_noted",
                                  "regulation_concerns": "not_noted"},
        },
        "goals": [
            {"goal_id": "g1", "domain": "communication",
             "text": "Increase independent conversation initiations with peers to 3+ per session.",
             "status": "in_progress"},
            {"goal_id": "g2", "domain": "communication",
             "text": "Reduce average response latency during structured turn-taking.", "status": "in_progress"},
        ],
    },
    {
        "student_id": "demo_student_002",
        "name": "Bianca T.",
        "age": 7,
        "grade": "2nd",
        "focus": "daily_living",
        "profile_summary": (
            "Demo student with irregular sleep and routine, and parent/school notes of morning "
            "routine difficulty and transitions on low-sleep days."
        ),
        "health": {
            "sleep_mean": 6.6, "sleep_sd": 0.95, "bedtime_base_min": 145, "bedtime_sd_min": 55,
            "routine_mean": 0.55, "routine_sd": 0.12, "steps_mean": 4900, "steps_sd": 1500,
            "exercise_mean": 15, "exercise_sd": 8, "resting_hr": 86, "hrv_mean": 38,
            "elevated_hr_lambda": 1.8, "elevated_hr_low_sleep_bonus": 1.3,
        },
        "behavior_weights": {
            "initiate": 2, "respond": 3, "greet": 2, "peer": 2, "join_play": 2, "decline_play": 1,
            "help": 2, "frustration": 2, "break": 2, "transition_resist": 3, "daily_living": 2,
            "coping": 2, "topic_maintain": 2, "expressive": 2,
        },
        "audio_turn_gap": (1.6, 3.0),
        "video_bias": {"repetitive_hand": 0.2, "repetitive_body": 0.4, "fine_motor": 0.6},
        "notes_bias": {"transition": 0.6, "dysregulation": 0.5, "communication": 0.1,
                       "morning": 0.7, "sleep": 0.4},
        "assessment": {
            "domain_scores": {"communication": 90, "daily_living": 74, "socialization": 88, "motor_skills": 94},
            "subdomain_scores": {
                "receptive": 12, "expressive": 11, "written": 11,
                "personal": 7, "domestic": 8, "community": 8,
                "interpersonal_relationships": 11, "play_and_leisure": 12, "coping_skills": 9,
                "gross_motor": 13, "fine_motor": 12,
            },
            "maladaptive_notes": {"internalizing_concerns": "monitor", "externalizing_concerns": "monitor",
                                  "regulation_concerns": "elevated"},
        },
        "goals": [
            {"goal_id": "g1", "domain": "daily_living",
             "text": "Complete morning routine steps independently with a visual schedule.",
             "status": "in_progress"},
            {"goal_id": "g2", "domain": "emotional_regulation",
             "text": "Use a calming strategy during difficult transitions.", "status": "in_progress"},
        ],
    },
    {
        "student_id": "demo_student_003",
        "name": "Carlos M.",
        "age": 9,
        "grade": "4th",
        "focus": "socialization",
        "profile_summary": (
            "Demo student with fewer peer-interaction events and parent notes about difficulty "
            "joining group play, alongside otherwise typical session data."
        ),
        "health": {
            "sleep_mean": 7.8, "sleep_sd": 0.5, "bedtime_base_min": 70, "bedtime_sd_min": 25,
            "routine_mean": 0.72, "routine_sd": 0.08, "steps_mean": 6500, "steps_sd": 1400,
            "exercise_mean": 30, "exercise_sd": 10, "resting_hr": 80, "hrv_mean": 46,
            "elevated_hr_lambda": 1.0, "elevated_hr_low_sleep_bonus": 0.6,
        },
        "behavior_weights": {
            "initiate": 2, "respond": 3, "greet": 1, "peer": 0, "join_play": 0, "decline_play": 3,
            "help": 2, "frustration": 1, "break": 1, "transition_resist": 1, "daily_living": 1,
            "coping": 1, "topic_maintain": 2, "expressive": 2,
        },
        "audio_turn_gap": (1.4, 2.6),
        "video_bias": {"repetitive_hand": 0.15, "repetitive_body": 0.2, "fine_motor": 0.7},
        "notes_bias": {"transition": 0.15, "dysregulation": 0.1, "play": 0.6, "socialization": 0.4},
        "assessment": {
            "domain_scores": {"communication": 88, "daily_living": 90, "socialization": 76, "motor_skills": 93},
            "subdomain_scores": {
                "receptive": 11, "expressive": 11, "written": 10,
                "personal": 12, "domestic": 11, "community": 11,
                "interpersonal_relationships": 7, "play_and_leisure": 8, "coping_skills": 8,
                "gross_motor": 12, "fine_motor": 11,
            },
            "maladaptive_notes": {"internalizing_concerns": "monitor", "externalizing_concerns": "not_noted",
                                  "regulation_concerns": "not_noted"},
        },
        "goals": [
            {"goal_id": "g1", "domain": "socialization",
             "text": "Join a peer play activity with adult prompting, fading to independent entry.",
             "status": "in_progress"},
            {"goal_id": "g2", "domain": "socialization",
             "text": "Initiate a greeting with a peer 2+ times per session.", "status": "not_started"},
        ],
    },
    {
        "student_id": "demo_student_004",
        "name": "Dara K.",
        "age": 6,
        "grade": "1st",
        "focus": "motor",
        "profile_summary": (
            "Demo student with hand-tracking repetitive-movement candidates and a relative "
            "fine-motor profile of interest; strong physical activity otherwise."
        ),
        "health": {
            "sleep_mean": 7.9, "sleep_sd": 0.5, "bedtime_base_min": 65, "bedtime_sd_min": 22,
            "routine_mean": 0.7, "routine_sd": 0.09, "steps_mean": 7600, "steps_sd": 1700,
            "exercise_mean": 36, "exercise_sd": 12, "resting_hr": 84, "hrv_mean": 44,
            "elevated_hr_lambda": 1.1, "elevated_hr_low_sleep_bonus": 0.6,
        },
        "behavior_weights": {
            "initiate": 2, "respond": 3, "greet": 2, "peer": 2, "join_play": 2, "decline_play": 1,
            "help": 3, "frustration": 2, "break": 1, "transition_resist": 1, "daily_living": 1,
            "coping": 1, "topic_maintain": 1, "expressive": 1,
        },
        "audio_turn_gap": (1.4, 2.8),
        "video_bias": {"repetitive_hand": 0.9, "repetitive_body": 0.3, "fine_motor": 0.9},
        "notes_bias": {"transition": 0.15, "dysregulation": 0.1, "motor": 0.5},
        "assessment": {
            "domain_scores": {"communication": 92, "daily_living": 91, "socialization": 89, "motor_skills": 79},
            "subdomain_scores": {
                "receptive": 12, "expressive": 12, "written": 9,
                "personal": 12, "domestic": 11, "community": 11,
                "interpersonal_relationships": 11, "play_and_leisure": 12, "coping_skills": 10,
                "gross_motor": 12, "fine_motor": 7,
            },
            "maladaptive_notes": {"internalizing_concerns": "not_noted", "externalizing_concerns": "monitor",
                                  "regulation_concerns": "monitor"},
        },
        "goals": [
            {"goal_id": "g1", "domain": "motor",
             "text": "Improve pencil grasp and letter formation during writing tasks.",
             "status": "in_progress"},
            {"goal_id": "g2", "domain": "motor",
             "text": "Build tolerance for fine-motor manipulatives (beads, scissors).", "status": "in_progress"},
        ],
    },
    {
        "student_id": "demo_student_005",
        "name": "Ella P.",
        "age": 10,
        "grade": "5th",
        "focus": "control",
        "profile_summary": (
            "Demo student with a stronger overall adaptive profile and very consistent routines; "
            "used as a comparison/reference profile in the cohort views."
        ),
        "health": {
            "sleep_mean": 9.0, "sleep_sd": 0.35, "bedtime_base_min": 45, "bedtime_sd_min": 12,
            "routine_mean": 0.9, "routine_sd": 0.05, "steps_mean": 8000, "steps_sd": 1100,
            "exercise_mean": 42, "exercise_sd": 10, "resting_hr": 78, "hrv_mean": 52,
            "elevated_hr_lambda": 0.6, "elevated_hr_low_sleep_bonus": 0.3,
        },
        "behavior_weights": {
            "initiate": 4, "respond": 3, "greet": 3, "peer": 4, "join_play": 3, "decline_play": 0,
            "help": 1, "frustration": 1, "break": 1, "transition_resist": 1, "daily_living": 3,
            "coping": 2, "topic_maintain": 3, "expressive": 3,
        },
        "audio_turn_gap": (1.0, 2.0),
        "video_bias": {"repetitive_hand": 0.1, "repetitive_body": 0.15, "fine_motor": 0.8},
        "notes_bias": {"transition": 0.08, "dysregulation": 0.05, "positive": 0.5},
        "assessment": {
            "domain_scores": {"communication": 98, "daily_living": 100, "socialization": 97, "motor_skills": 99},
            "subdomain_scores": {
                "receptive": 13, "expressive": 13, "written": 12,
                "personal": 14, "domestic": 13, "community": 13,
                "interpersonal_relationships": 13, "play_and_leisure": 13, "coping_skills": 12,
                "gross_motor": 13, "fine_motor": 12,
            },
            "maladaptive_notes": {"internalizing_concerns": "not_noted", "externalizing_concerns": "not_noted",
                                  "regulation_concerns": "not_noted"},
        },
        "goals": [
            {"goal_id": "g1", "domain": "socialization",
             "text": "Generalize peer-leadership skills to unstructured settings.", "status": "in_progress"},
        ],
    },
]

DEMO_DAYS = 60
SEED = 20260701
