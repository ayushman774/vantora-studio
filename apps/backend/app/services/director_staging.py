"""Extract explicit blocking notes for deterministic Director drafts."""

import re

from app.services.director_planning import MAX_DIRECTION_LENGTH

STAGING_NOTE = re.compile(
    r"^[^\S\r\n]*(?P<label>character placement|placement|blocking|action)[^\S\r\n]*:"
    r"[^\S\r\n]*(?P<note>[^\r\n]*)",
    re.IGNORECASE | re.MULTILINE,
)


def recommend_staging(brief: str) -> tuple[str, str]:
    placements = []
    actions = []
    for match in STAGING_NOTE.finditer(brief):
        note = match["note"].strip()
        if note:
            notes = actions if match["label"].lower() == "action" else placements
            notes.append(note)

    placement = "\n".join(placements)[:MAX_DIRECTION_LENGTH].rstrip()
    action = "\n".join(actions) or STAGING_NOTE.sub("", brief).strip()
    if not placement:
        placement = "If a character is visible, keep their position and movement readable within the frame."
    if not action:
        action = "Hold on the described staging until the next story beat."
    return placement, action
