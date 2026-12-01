"""Generate frame-relative proposals without accessing the database."""

import re
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.api.v1.visual_layer_keyframes import KeyframeCreate

Easing = Literal["linear", "ease-in", "ease-out", "ease-in-out"]
ACTION_PATTERN = re.compile(r"(fade in|fade out|hold) for ([1-9][0-9]{0,4}) frames?")


class PlannedKeyframe(KeyframeCreate):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)
    easing: Easing = "linear"


class PlanningContext(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)

    layer_id: str = Field(min_length=1, pattern=r"\S")
    hold_frames: int = Field(ge=1, le=100000)
    initial: PlannedKeyframe

    @model_validator(mode="after")
    def check_start(self) -> Self:
        if self.initial.frame_offset >= self.hold_frames:
            raise ValueError("Starting keyframe falls outside the storyboard hold")
        return self


class AnimationPlan(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)

    source: Literal["deterministic", "model"] = "deterministic"
    context: PlanningContext
    keyframes: tuple[PlannedKeyframe, ...] = Field(min_length=2, max_length=21)

    @model_validator(mode="after")
    def check_timing(self) -> Self:
        if self.keyframes[0].frame_offset != self.context.initial.frame_offset:
            raise ValueError("Plan must begin at the requested frame")
        offsets = [keyframe.frame_offset for keyframe in self.keyframes]
        if any(left >= right for left, right in zip(offsets, offsets[1:])):
            raise ValueError("Proposed keyframes must use strictly increasing offsets")
        if offsets[-1] >= self.context.hold_frames:
            raise ValueError("Plan extends beyond the storyboard hold")
        return self


class UnsupportedInstruction(ValueError):
    """The instruction is outside the deterministic planner's grammar."""


def plan_animation(instruction: str, context: PlanningContext) -> AnimationPlan:
    """Support fades and holds joined by 'then', with durations in frames.

    A duration is the difference between two frame offsets. Each fade
    starts from the current opacity and preserves the other transform values.
    """
    if len(instruction) > 1000:
        raise UnsupportedInstruction("Instruction must contain at most 1000 characters")

    clauses = re.split(r",? then ", " ".join(instruction.casefold().split()).rstrip("."))
    if len(clauses) > 20:
        raise UnsupportedInstruction("A plan supports at most 20 actions")

    current = context.initial
    keyframes = [PlannedKeyframe(**{**current.model_dump(), "easing": "linear"})]
    for clause in clauses:
        match = ACTION_PATTERN.fullmatch(clause)
        if match is None:
            raise UnsupportedInstruction(
                "Use 'fade in', 'fade out', or 'hold' followed by 'for N frames'"
            )
        action, duration = match.groups()
        opacity = {"fade in": 1.0, "fade out": 0.0}.get(action, current.opacity)
        current = PlannedKeyframe(
            **{
                **current.model_dump(),
                "frame_offset": current.frame_offset + int(duration),
                "opacity": opacity,
                "easing": "linear",
            }
        )
        keyframes.append(current)

    return AnimationPlan(context=context, keyframes=tuple(keyframes))
