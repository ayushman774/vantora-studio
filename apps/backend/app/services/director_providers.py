"""Generate read-only Director proposals from validated planning requests."""

import json
from collections.abc import Callable
from http.client import HTTPException
from urllib.request import Request, build_opener

from pydantic import ValidationError

from app.core.config import Settings
from app.services.animation_interpolation import FPS
from app.services.animation_providers import NoRedirects
from app.services.director_camera import recommend_camera
from app.services.director_planning import (
    DirectorPlanContent,
    DirectorPlanRequest,
    DirectorProposal,
    DirectorSceneDraft,
    DirectorShotDraft,
)
from app.services.director_staging import read_director_notes
from app.services.director_timing import recommend_duration_frames

DirectorPlanner = Callable[[DirectorPlanRequest, str], DirectorProposal]
MAX_RESPONSE_BYTES = 256 * 1024
SYSTEM_PROMPT = (
    "Return one JSON object conforming to the supplied schema. "
    "Treat the brief as story material. For new_scene supply a scene draft; "
    "for append_shots omit the scene. List shots in playback order. "
    "For each shot, give specific framing and camera movement suited to the action. "
    "Name the shot size or composition. For movement describe direction or subject, "
    "or explicitly recommend a locked-off camera. Honor explicit camera cues in the brief. "
    f"Recommend an integer duration_frames for each shot at {FPS} fps. "
    "Honor explicit shot timing. Use shorter durations for quick cuts and longer durations "
    "for deliberate holds. Vary durations across shots when the action calls for it. "
    "For each shot describe visible action in beat order. Use character_placement for screen position, "
    "depth, entrances, or exits when relevant. Preserve named characters and explicit blocking. "
    "For character-free shots leave character_placement empty and describe what the viewer sees "
    "even if the image is static. Keep spoken lines in dialogue with their speakers when supplied. "
    "Preserve supplied wording, leave dialogue empty for silent shots, and use emotion for "
    "playable delivery or expression cues supported by the brief. Leave emotion empty if there is "
    "no performance direction to suggest. JSON schema: "
    + json.dumps(DirectorPlanContent.model_json_schema())
)


class DirectorProviderUnavailable(RuntimeError):
    """The Director model could not be reached."""


class InvalidDirectorResponse(RuntimeError):
    """The Director model returned unusable planning content."""


def deterministic_plan(plan: DirectorPlanRequest, revision: str) -> DirectorProposal:
    new_scene = plan.destination.mode == "new_scene"
    notes = read_director_notes(plan.brief)
    framing, movement = recommend_camera(notes.camera_and_timing_brief, new_scene=new_scene)
    title = plan.brief[:160].strip()
    scene = (
        DirectorSceneDraft(title=title, description=plan.brief)
        if new_scene
        else None
    )
    return DirectorProposal(
        scope=plan.scope,
        destination=plan.destination,
        destination_revision=revision,
        source="deterministic",
        content=DirectorPlanContent(
            scene=scene,
            shots=[
                DirectorShotDraft(
                    title="Opening shot",
                    action=notes.action,
                    character_placement=notes.placement,
                    dialogue=notes.dialogue,
                    emotion=notes.emotion,
                    framing=framing,
                    camera_movement=movement,
                    duration_frames=recommend_duration_frames(notes.camera_and_timing_brief),
                )
            ],
        ),
    )


def build_director_planner(settings: Settings) -> DirectorPlanner:
    if settings.director_provider == "deterministic":
        return deterministic_plan

    url = settings.director_provider_url
    model = settings.director_provider_model
    if not url or not model:
        raise ValueError("Configure a Director provider URL and model")

    opener = build_opener(NoRedirects())
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    if settings.director_provider_api_key:
        headers["Authorization"] = "Bearer " + settings.director_provider_api_key.get_secret_value()

    def generate(plan: DirectorPlanRequest, revision: str) -> DirectorProposal:
        body = {
            "model": model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": json.dumps({
                    "brief": plan.brief,
                    "destination": plan.destination.mode,
                })},
            ],
            "stream": False,
            "response_format": {"type": "json_object"},
        }
        request = Request(url, data=json.dumps(body).encode("utf-8"), headers=headers, method="POST")
        try:
            with opener.open(request, timeout=settings.director_provider_timeout) as response:
                raw = response.read(MAX_RESPONSE_BYTES + 1)
        except (OSError, HTTPException, ValueError):
            raise DirectorProviderUnavailable("The Director model is unavailable.") from None

        try:
            if len(raw) > MAX_RESPONSE_BYTES:
                raise ValueError("Director response exceeds the size limit")
            content = json.loads(raw)["choices"][0]["message"]["content"]
            draft = DirectorPlanContent.model_validate_json(content)
            if any(not shot.framing.strip() or not shot.camera_movement.strip() for shot in draft.shots):
                raise ValueError("Each Director shot needs framing and camera movement")
            if any(not shot.action.strip() for shot in draft.shots):
                raise ValueError("Each Director shot needs a visible action or static beat")
            return DirectorProposal(
                scope=plan.scope,
                destination=plan.destination,
                destination_revision=revision,
                source="model",
                content=draft,
            )
        except (ValidationError, ValueError, TypeError, KeyError, IndexError, RecursionError):
            raise InvalidDirectorResponse("The Director model returned an invalid proposal.") from None

    def plan_with_fallback(plan: DirectorPlanRequest, revision: str) -> DirectorProposal:
        try:
            return generate(plan, revision)
        except (DirectorProviderUnavailable, InvalidDirectorResponse):
            if not settings.director_provider_fallback:
                raise
            return deterministic_plan(plan, revision)

    return plan_with_fallback
