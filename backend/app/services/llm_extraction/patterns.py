"""Deterministic extraction patterns used by the mock extractor.

Each rule is (event_type, compiled regex, confidence, value). Rules apply to
STUDENT utterances only. Deliberately transparent: a reviewer can trace any
extracted event back to the exact rule and quote that produced it.
"""

import re

RULES = [
    ("social_greeting", re.compile(r"^(hi|hello|hey|good morning|good afternoon|bye|goodbye)\b", re.I), 0.85, "greeting"),
    ("requested_help", re.compile(r"\b(can you help|help me|i need help|how do i|can you show me)\b", re.I), 0.88, "help request"),
    ("asked_for_break", re.compile(r"\b(can i (take|have) a break|need a break|break after this)\b", re.I), 0.86, "break request"),
    ("expressed_frustration", re.compile(r"\b(too hard|i can'?t do (this|it)|i give up|not fair|i hate)\b", re.I), 0.78, "frustration"),
    ("transition_difficulty", re.compile(r"\b(i don'?t want to (stop|go|leave|clean)|not yet|(five|ten) more minutes)\b", re.I), 0.74, "resisted transition"),
    ("initiated_conversation", re.compile(r"\b(do you want|wanna|let'?s|can we (play|build|do)|look (at|what)|guess what|watch this)\b", re.I), 0.84, "initiation"),
    ("joined_play", re.compile(r"\b(i('| wi)ll play|okay,? i('| wi)ll try|count me in|yes,? let'?s play)\b", re.I), 0.8, "joined play"),
    ("peer_interaction", re.compile(r"\b(your turn|my turn|you can have|here you go|thank(s| you)|trade you)\b", re.I), 0.76, "peer exchange"),
    ("shifted_topic", re.compile(r"^(anyway|by the way|can we talk about something else|different question)\b", re.I), 0.7, "topic shift"),
    ("daily_living_skill_evidence", re.compile(r"\bi (washed|packed|cleaned|tied|zipped|made my|brushed|put away)\b", re.I), 0.72, "self-care/routine report"),
    ("coping_strategy_observed", re.compile(r"\b(take a breath|count to (ten|10)|squeeze the|calm(ing)? corner)\b", re.I), 0.7, "coping strategy"),
]

# Positional / structural heuristics (not simple keyword matches)
RESPONDED_CONF = 0.8
MAINTAINED_TOPIC_CONF = 0.55
EXPRESSIVE_MARKER_CONF = 0.5
EXPRESSIVE_MIN_WORDS = 12
MAINTAINED_MIN_WORDS = 8
