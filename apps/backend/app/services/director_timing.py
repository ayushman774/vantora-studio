"""Deterministic shot duration recommendations from explicit timing and pacing cues."""

import re
from decimal import ROUND_HALF_UP, Decimal

from app.services.animation_interpolation import FPS
from app.services.director_planning import MAX_SHOT_FRAMES

SHOT_TIMING = re.compile(
    r"\b(?:shot duration\s*[:=]?|hold for|hold the shot for)\s*"
    r"(?:(?P<frames>\d{1,9})\s*frames?|"
    r"(?P<seconds>\d{1,9}(?:\.\d{1,6})?)\s*(?:seconds?|secs?|s))\b",
    re.IGNORECASE,
)
PACING = re.compile(
    r"\b(?:(?P<quick>quick cut|brief glance|fast[- ]paced)|"
    r"(?P<slow>lingering shot|long hold|slow[- ]paced))\b",
    re.IGNORECASE,
)


def recommend_duration_frames(brief: str) -> int:
    for timing in SHOT_TIMING.finditer(brief):
        if timing["frames"] is not None:
            frames = int(timing["frames"])
        else:
            seconds = Decimal(timing["seconds"])
            frames = int((seconds * FPS).to_integral_value(rounding=ROUND_HALF_UP))
            if seconds > 0:
                frames = max(1, frames)
        if frames > 0:
            return min(frames, MAX_SHOT_FRAMES)

    pace = PACING.search(brief)
    if pace is None:
        return 3 * FPS
    return (1 if pace["quick"] else 5) * FPS
