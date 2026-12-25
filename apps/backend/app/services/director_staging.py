"""Extract explicit staging and performance notes for deterministic Director drafts."""

import re
from dataclasses import dataclass

from app.services.director_planning import MAX_DIRECTION_LENGTH

DIRECTOR_NOTE = re.compile(
    r"^[^\S\r\n]*(?P<label>character placement|placement|blocking|action|dialogue|emotion)"
    r"[^\S\r\n]*:[^\S\r\n]*(?P<note>[^\r\n]*)",
    re.IGNORECASE | re.MULTILINE,
)


@dataclass(frozen=True)
class DirectorNotes:
    placement: str
    action: str
    dialogue: str
    emotion: str
    camera_and_timing_brief: str


def read_director_notes(brief: str) -> DirectorNotes:
    notes = {"placement": [], "action": [], "dialogue": [], "emotion": []}
    for match in DIRECTOR_NOTE.finditer(brief):
        label = match["label"].lower()
        field = label if label in notes else "placement"
        note = match["note"].strip()
        if note:
            notes[field].append(note)

    placement = "\n".join(notes["placement"])[:MAX_DIRECTION_LENGTH].rstrip()
    action = "\n".join(notes["action"]) or DIRECTOR_NOTE.sub("", brief).strip()
    camera_and_timing_brief = DIRECTOR_NOTE.sub(
        lambda match: "" if match["label"].lower() in {"dialogue", "emotion"} else match[0],
        brief,
    )
    return DirectorNotes(
        placement=placement or "If a character is visible, keep their position and movement readable within the frame.",
        action=action or "Hold on the described staging until the next story beat.",
        dialogue="\n".join(notes["dialogue"]),
        emotion="\n".join(notes["emotion"])[:MAX_DIRECTION_LENGTH].rstrip(),
        camera_and_timing_brief=camera_and_timing_brief,
    )
