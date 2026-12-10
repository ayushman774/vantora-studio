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


@pytest.mark.parametrize("instruction", ["", "move left", "hold for 0 frames", "hold for 0.5 frames"])
def test_rejects_unsupported_instructions(instruction):
    with pytest.raises(UnsupportedInstruction):
        plan_animation(instruction, context())


def test_last_available_frame_is_valid():
    assert plan_animation("hold for 1 frame", context(5)).keyframes[-1].frame_offset == 4
    with pytest.raises(ValidationError, match="beyond the storyboard hold"):
        plan_animation("hold for 2 frames", context(5))


def test_seconds_and_frames_can_be_combined_from_a_nonzero_start():
    plan = plan_animation("hold for 2 seconds, then fade in for 0.5 seconds, then hold for 1 frame", context(70))
    assert [point.frame_offset for point in plan.keyframes] == [3, 51, 63, 64]


def test_seconds_round_to_nearest_frame_with_ties_up():
    assert plan_animation("hold for 0.0625 seconds", context()).keyframes[-1].frame_offset == 5
    with pytest.raises(UnsupportedInstruction, match="zero frames"):
        plan_animation("hold for 0.02 seconds", context())
    with pytest.raises(ValidationError, match="beyond the storyboard hold"):
        plan_animation("hold for 2 seconds", context())


def test_relative_moves_preserve_other_transforms_and_compose_with_fades():
    plan = plan_animation(
        "move left by 12 pixels for 2 frames, then move up by 3 px for 1 frame, "
        "then move right by 9 pixels for 4 frames, then move down by 1 pixel for 1 frame, "
        "then fade in for 2 frames",
        context(),
    )
    points = plan.keyframes
    assert [point.frame_offset for point in points] == [3, 5, 6, 10, 11, 13]
    assert [(point.position_x, point.position_y) for point in points] == [
        (23, 0), (11, 0), (11, -3), (20, -3), (20, -2), (20, -2),
    ]
    assert [point.opacity for point in points] == [0, 0, 0, 0, 0, 1]
    assert all(point.scale == 1 and point.rotation == 0 for point in points)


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
