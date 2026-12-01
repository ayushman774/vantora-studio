import pytest
from pydantic import ValidationError

from app.services.animation_planning import (
    AnimationPlan,
    PlannedKeyframe,
    PlanningContext,
    UnsupportedInstruction,
    plan_animation,
)


def context(hold_frames=48):
    return PlanningContext(
        layer_id="layer-1",
        hold_frames=hold_frames,
        initial=PlannedKeyframe(frame_offset=3, position_x=23, opacity=0),
    )


def test_plans_fades_and_hold_with_relative_offsets():
    initial_context = context()
    instruction = "Fade in for 12 frames, then hold for 10 frames then fade out for 1 frame."
    plan = plan_animation(instruction, initial_context)

    assert plan == plan_animation(instruction, initial_context)
    assert plan.source == "deterministic"
    assert [keyframe.frame_offset for keyframe in plan.keyframes] == [3, 15, 25, 26]
    assert [keyframe.opacity for keyframe in plan.keyframes] == [0, 1, 1, 0]
    assert all(keyframe.position_x == 23 for keyframe in plan.keyframes)
    assert initial_context.initial.opacity == 0


@pytest.mark.parametrize("instruction", ["", "move left", "hold for 0 frames", "hold for 2 seconds"])
def test_rejects_unsupported_instructions(instruction):
    with pytest.raises(UnsupportedInstruction):
        plan_animation(instruction, context())


def test_last_available_frame_is_valid():
    assert plan_animation("hold for 1 frame", context(5)).keyframes[-1].frame_offset == 4
    with pytest.raises(ValidationError, match="beyond the storyboard hold"):
        plan_animation("hold for 2 frames", context(5))


@pytest.mark.parametrize("field,value", [
    ("frame_offset", "0"),
    ("position_x", float("nan")),
    ("scale", 0),
    ("opacity", 1.01),
    ("easing", "unknown"),
])
def test_rejects_invalid_keyframe_fields(field, value):
    with pytest.raises(ValidationError):
        PlannedKeyframe(**{"frame_offset": 0, field: value})


def test_rejects_duplicate_offsets_in_proposed_plan():
    initial_context = context()
    with pytest.raises(ValidationError, match="strictly increasing"):
        AnimationPlan(context=initial_context, keyframes=(initial_context.initial,) * 2)
