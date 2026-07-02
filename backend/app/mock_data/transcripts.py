"""Synthesize realistic session transcripts from per-student behavior weights.

The generated utterances are deliberately written to contain phrases the
mock LLM extractor's rules match, and to interleave provider/peer questions
before student answers so the positional heuristics (responded_to_question,
maintained_topic, expressive_language_marker) fire. This means the demo
transcripts flow through the *real* extraction path and every extracted
event traces back to a verbatim quote.
"""

import random

# Each builder returns a list of (speaker, text) turns.
_GREETINGS_STUDENT = [
    "Hi! Good morning.", "Hello, good morning everyone.", "Hey, good morning!",
    "Good morning, I'm ready.",
]
_INITIATE = [
    "Do you want to see the tower I built?", "Let's play the matching game next.",
    "Can we build a marble run today?", "Guess what I did this weekend!",
    "Watch this, I can balance three blocks.", "Look at the picture I drew.",
    "Wanna race the cars with me?", "Let's read the dinosaur book together.",
]
_INITIATE_LONG = [
    "Do you want to hear about the really big marble run I made at home with two ramps and a funnel?",
    "Let's build a city with a road and a bridge and a tunnel and then drive the cars all the way through it.",
]
_QUESTIONS = [
    "What did you build this weekend?", "How did you make the tower so tall?",
    "What happened first in your story?", "Which color do you want to use?",
    "What did you have for breakfast today?", "Who did you play with at recess?",
]
_ANSWERS_SHORT = ["I used the red blocks.", "It was fun.", "I played outside.", "Pancakes.", "The blue one."]
_ANSWERS_MED = [
    "First the marble goes down the ramp and then it spins around in the funnel.",
    "I stacked the big blocks on the bottom so it would not fall over.",
    "We played tag and then we went on the swings for a while.",
]
_ANSWERS_LONG = [
    "First I put the big blocks on the bottom and then the medium ones and then I carefully balanced the small ones on the very top so the whole tower would not fall down.",
    "At recess I played tag with two of my friends and then we all went to the sandbox and built a giant castle with a moat around it before the bell rang.",
]
_PEER = [
    ("peer", "Can I try the marble run too?"), ("student", "Okay, your turn. You can have the blue marble."),
]
_PEER_ALT = [
    ("student", "Here you go, you can have this one."), ("peer", "Thanks!"), ("student", "Thank you, my turn now."),
]
_JOIN_PLAY = [("peer", "Do you want to play with us?"), ("student", "Okay, I'll try. Count me in.")]
_DECLINE_PLAY = [
    ("peer", "Come play tag with us!"),
    ("student", "I'll just watch for now."),
]  # note: "I'll just watch" is intentionally NOT a joined_play match
_HELP = [("student", "Can you help me with the first word?"), ("provider", "Of course. Start with the letter M.")]
_FRUSTRATION = [("student", "This is too hard."), ("provider", "Let's take a breath and try one letter at a time.")]
_BREAK = [("student", "Can I take a break after this line?"), ("provider", "Yes, one line and then a break.")]
_TRANSITION = [
    ("provider", "Let's clean up and switch to writing."),
    ("student", "I don't want to stop yet. Five more minutes?"),
    ("provider", "Two more minutes, then writing. Deal?"),
    ("student", "Deal."),
]
_DAILY_LIVING = [("student", "I packed my own backpack this morning."), ("provider", "That is great independence.")]
_COPING = [("student", "I'm going to take a breath and count to ten."), ("provider", "Good choice.")]

# Manual observation note text pools by category (used by the generator).
NOTE_TEXTS = {
    "morning_routine_difficulty": [
        "Rough morning getting ready; needed several prompts to finish the routine.",
        "Slow to start today, resisted getting dressed and packing the bag.",
        "Morning routine took much longer than usual; lots of reminders needed.",
    ],
    "transition_difficulty": [
        "Hard transition from free play to table work; needed extra support.",
        "Struggled to switch activities this afternoon; became upset at cleanup.",
        "Difficult transition after recess; took several minutes to settle.",
    ],
    "dysregulation_report": [
        "Became dysregulated mid-morning; cried and needed a break in the calm corner.",
        "Escalated during a change in plans; recovered after a movement break.",
        "Big feelings today after an unexpected schedule change.",
    ],
    "calming_strategy": [
        "Used deep breathing independently to calm down — nice self-regulation.",
        "Chose the calm corner and returned to the group on their own.",
    ],
    "routine_note": [
        "Completed the full afternoon routine independently.",
        "Followed the visual schedule without reminders today.",
    ],
    "play_note": [
        "Watched peers play but did not join without an adult prompt.",
        "Stayed on the edge of the group during recess games.",
        "Interested in the game but needed support to enter play.",
    ],
    "communication_note": [
        "Answered questions but rarely started conversations on their own.",
        "Long pauses before responding during group discussion.",
    ],
    "motor_note": [
        "Fatigued quickly during writing; frequent hand shaking observed.",
        "Difficulty with scissors during the craft activity.",
    ],
    "sleep_note": [
        "Parent reports a late bedtime and restless night.",
        "Family notes disrupted sleep; child woke several times.",
    ],
    "positive_note": [
        "Great day — led a group activity and helped a classmate.",
        "Strong focus and independence across all activities.",
    ],
    "hydration": ["Reminded to drink water; finished the whole bottle."],
}


def synth_transcript(weights: dict, start_time: str, rng: random.Random) -> list[dict]:
    """Return a list of {t, speaker, text} utterances for one session."""
    pool = []
    for key, w in weights.items():
        pool.extend([key] * int(w))
    if not pool:
        pool = ["respond"]

    n_body = rng.randint(9, 15)
    tokens = [rng.choice(pool) for _ in range(n_body)]

    turns: list[tuple[str, str]] = []
    if weights.get("greet", 0) > 0:
        turns.append(("provider", "Good morning! Are you ready to start?"))
        turns.append(("student", rng.choice(_GREETINGS_STUDENT)))

    ensured_respond = False
    for tok in tokens:
        if tok == "initiate":
            turns.append(("student", rng.choice(_INITIATE)))
        elif tok == "respond":
            turns.append(("provider", rng.choice(_QUESTIONS)))
            r = rng.random()
            ans = rng.choice(_ANSWERS_LONG) if r < 0.25 else rng.choice(_ANSWERS_MED) if r < 0.7 else rng.choice(_ANSWERS_SHORT)
            turns.append(("student", ans))
            ensured_respond = True
        elif tok == "greet":
            turns.append(("student", rng.choice(_GREETINGS_STUDENT)))
        elif tok == "peer":
            turns.extend(rng.choice([_PEER, _PEER_ALT]))
        elif tok == "join_play":
            turns.extend(_JOIN_PLAY)
        elif tok == "decline_play":
            turns.extend(_DECLINE_PLAY)
        elif tok == "help":
            turns.extend(_HELP)
        elif tok == "frustration":
            turns.extend(_FRUSTRATION)
        elif tok == "break":
            turns.extend(_BREAK)
        elif tok == "transition_resist":
            turns.extend(_TRANSITION)
        elif tok == "daily_living":
            turns.extend(_DAILY_LIVING)
        elif tok == "coping":
            turns.extend(_COPING)
        elif tok == "topic_maintain":
            turns.append(("provider", rng.choice(_QUESTIONS)))
            turns.append(("student", rng.choice(_ANSWERS_MED)))
        elif tok == "expressive":
            if weights.get("initiate", 0) >= 3 and rng.random() < 0.5:
                turns.append(("student", rng.choice(_INITIATE_LONG)))
            else:
                turns.append(("provider", rng.choice(_QUESTIONS)))
                turns.append(("student", rng.choice(_ANSWERS_LONG)))

    if not ensured_respond:
        turns.insert(2, ("student", rng.choice(_ANSWERS_MED)))
        turns.insert(2, ("provider", rng.choice(_QUESTIONS)))

    # Assign timestamps
    utterances = []
    t = 0.0
    for speaker, text in turns:
        t += rng.uniform(4.0, 13.0)
        utterances.append({"t": round(t, 1), "speaker": speaker, "text": text})
    return utterances
