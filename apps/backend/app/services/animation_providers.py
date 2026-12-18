"""Optional model-backed planning with deterministic fallback."""

import json
from collections.abc import Callable
from http.client import HTTPException as HTTPClientError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from app.core.config import Settings
from app.services.animation_planning import (
    AnimationPlan,
    PlannedKeyframe,
    PlanningContext,
    UnsupportedInstruction,
    plan_animation,
)

AnimationPlanner = Callable[[str, PlanningContext], AnimationPlan]
MAX_PROVIDER_BYTES = 65536
SYSTEM_PROMPT = (
    "Generate a JSON object with a keyframes array for one visual layer at 24 fps. "
    "Return only JSON. Use 2 to 21 keyframes, with integer frame_offset values in "
    "strictly increasing order starting at initial.frame_offset and below hold_frames. "
    "For each keyframe provide frame_offset, position_x and position_y in pixels "
    "(-10000 to 10000), scale (greater than 0, up to 10), rotation in degrees "
    "(-3600 to 3600), opacity (0 to 1), and easing (linear, ease-in, ease-out, or "
    "ease-in-out). Easing controls the segment after that keyframe. Start from the "
    "initial transform unless the animation requires a different starting transform. "
    "If the instruction cannot be planned within these constraints, return a JSON "
    "object with an empty keyframes array."
)


class ProviderUnavailable(RuntimeError):
    """The configured model could not return a response."""


class InvalidProviderPlan(RuntimeError):
    """The provider response cannot be used as an animation proposal."""


class ModelKeyframe(PlannedKeyframe):
    @model_validator(mode="before")
    @classmethod
    def require_all_fields(cls, value):
        if not isinstance(value, dict) or value.keys() != cls.model_fields.keys():
            raise ValueError("Model keyframes must include every transform field")
        return value


class ModelProposal(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    keyframes: list[ModelKeyframe] = Field(min_length=2, max_length=21)


class NoRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def build_animation_planner(settings: Settings) -> AnimationPlanner:
    if settings.animation_provider == "deterministic":
        return plan_animation

    url = settings.animation_provider_url
    model = settings.animation_provider_model
    if url is None or model is None:
        raise ValueError("Configure an animation provider URL and model")
    opener = build_opener(NoRedirects())
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    if settings.animation_provider_api_key:
        headers["Authorization"] = "Bearer " + settings.animation_provider_api_key.get_secret_value()

    def generate(instruction: str, context: PlanningContext) -> AnimationPlan:
        # Share only the instruction, duration, and sampled transform with the provider.
        body = {
            "model": model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": json.dumps({
                    "instruction": instruction,
                    "hold_frames": context.hold_frames,
                    "initial": context.initial.model_dump(),
                })},
            ],
            "stream": False,
            "response_format": {"type": "json_object"},
        }
        request = Request(url, data=json.dumps(body).encode("utf-8"), headers=headers, method="POST")
        try:
            with opener.open(request, timeout=settings.animation_provider_timeout) as response:
                raw = response.read(MAX_PROVIDER_BYTES + 1)
        except (OSError, HTTPClientError, ValueError) as exc:
            raise ProviderUnavailable("Animation model is unavailable. Check the provider configuration.") from exc

        try:
            if len(raw) > MAX_PROVIDER_BYTES:
                raise ValueError("Provider response exceeds the size limit")
            content = json.loads(raw)["choices"][0]["message"]["content"]
            proposal = ModelProposal.model_validate_json(content)
            return AnimationPlan(source="model", context=context, keyframes=tuple(proposal.keyframes))
        except (ValidationError, ValueError, TypeError, KeyError, IndexError) as exc:
            raise InvalidProviderPlan("The animation model did not return a valid proposal. Try a simpler instruction.") from exc

    def plan(instruction: str, context: PlanningContext) -> AnimationPlan:
        try:
            return generate(instruction, context)
        except (ProviderUnavailable, InvalidProviderPlan) as original:
            if not settings.animation_provider_fallback:
                raise
            try:
                return plan_animation(instruction, context)
            except (UnsupportedInstruction, ValidationError):
                raise original from None

    return plan
