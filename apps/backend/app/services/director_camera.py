"""Deterministic framing and movement recommendations for Director drafts."""

import re


FRAMING_CUES = re.compile(
    r"\b(extreme close[- ]up|close[- ]up|over[- ]the[- ]shoulder|"
    r"medium wide shot|medium shot|wide shot|establishing shot|two[- ]shot)\b",
    re.IGNORECASE,
)
MOVEMENT_CUES = re.compile(
    r"\b(locked[- ]off|static camera|"
    r"(?:camera (?:pans?|tilts?)|pan|tilt) (?:left|right|up|down)|"
    r"(?:slow )?(?:push[- ]in|pull[- ]back)|"
    r"tracking shot|handheld camera)\b",
    re.IGNORECASE,
)
NEGATED_CUE = re.compile(r"\b(?:no|avoid|without|never|not)(?:\s+\w+){0,2}\s*$", re.IGNORECASE)


def first_camera_cue(pattern: re.Pattern[str], brief: str, default: str) -> str:
    for clause in re.split(r"[.!?;,:\n]", brief):
        for match in pattern.finditer(clause):
            if not NEGATED_CUE.search(clause[:match.start()]):
                return match.group().capitalize()
    return default


def recommend_camera(brief: str, *, new_scene: bool) -> tuple[str, str]:
    framing = first_camera_cue(
        FRAMING_CUES, brief, "Wide establishing shot" if new_scene else "Medium shot"
    )
    movement = first_camera_cue(MOVEMENT_CUES, brief, "Locked-off camera")
    return framing, movement
