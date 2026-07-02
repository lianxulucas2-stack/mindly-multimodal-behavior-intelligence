"""Mock speech-to-text: deterministic canned transcript.

Lets the full upload -> transcribe -> extract -> review pipeline run with
no model downloads. The transcript is seeded by the file name so repeated
uploads of the same file give the same output.
"""

import hashlib
import random
from pathlib import Path

from .base import SpeechToTextEngine

_SCRIPT_POOL = [
    ("provider", "Good morning! Are you ready to start?"),
    ("student", "Hi! Good morning."),
    ("provider", "What did you build this weekend?"),
    ("student", "I made a really big marble run with two ramps and a funnel at the end."),
    ("student", "Do you want to see the picture I drew of it?"),
    ("provider", "I would love to. Can you tell me what happens first?"),
    ("student", "First the marble goes down the ramp, then it spins in the funnel."),
    ("peer", "Can I try the marble run too?"),
    ("student", "Okay, your turn. You can have the blue marble."),
    ("provider", "Nice sharing. Now let's switch to writing practice."),
    ("student", "I don't want to stop yet. Five more minutes?"),
    ("provider", "Two more minutes, then writing. Deal?"),
    ("student", "Deal."),
    ("student", "Can you help me with the first word?"),
    ("provider", "Of course. Start with the letter M."),
    ("student", "This is too hard."),
    ("provider", "Let's take a breath together and try one letter at a time."),
    ("student", "Can I take a break after this line?"),
    ("provider", "Yes, one line and then a break."),
]


class MockSpeechToText(SpeechToTextEngine):
    name = "mock"

    def transcribe(self, audio_path: Path) -> list[dict]:
        seed = int(hashlib.sha256(audio_path.name.encode()).hexdigest(), 16) % (2**32)
        rng = random.Random(seed)
        n = rng.randint(12, len(_SCRIPT_POOL))
        t = 0.0
        utterances = []
        for speaker, text in _SCRIPT_POOL[:n]:
            t += rng.uniform(4.0, 14.0)
            utterances.append({"t": round(t, 1), "speaker": speaker, "text": text})
        return utterances
