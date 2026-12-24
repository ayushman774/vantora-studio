import pytest
from pydantic import ValidationError

from app.services.director_planning import (
    DirectorApplyRequest,
    DirectorPlanContent,
    DirectorPlanRequest,
    DirectorProposal,
)


@pytest.fixture
def reviewed_plan():
    return {
        "scope": {"project_id": "p1", "season_id": "s1", "episode_id": "e1"},
        "destination": {"mode": "append_shots", "scene_id": "scene1"},
        "destination_revision": "revision1",
        "content": {
            "shots": [
                {"title": "Wide shot", "duration_frames": 72},
                {"title": "Close-up", "duration_frames": 24},
            ]
        },
    }


@pytest.mark.parametrize("brief", ["", "   ", "a" * 10001])
def test_invalid_brief_is_rejected(reviewed_plan, brief):
    with pytest.raises(ValidationError, match="brief"):
        DirectorPlanRequest(
            scope=reviewed_plan["scope"], destination=reviewed_plan["destination"], brief=brief
        )


@pytest.mark.parametrize("destination", [{"mode": "append_shots"}, {"mode": "new_scene", "scene_id": "s1"}])
def test_destination_requires_matching_fields(reviewed_plan, destination):
    with pytest.raises(ValidationError, match="scene_id"):
        DirectorPlanRequest(scope=reviewed_plan["scope"], destination=destination, brief="A chase")


@pytest.mark.parametrize("frames", [0, 100001, "24", True])
def test_invalid_frame_counts_are_rejected(frames):
    with pytest.raises(ValidationError, match="duration_frames"):
        DirectorPlanContent(shots=[{"title": "Wide shot", "duration_frames": frames}])


@pytest.mark.parametrize("field", ["project_id", "number", "keyframes", "approved"])
def test_provider_cannot_supply_persistence_fields(field):
    with pytest.raises(ValidationError, match=field):
        DirectorPlanContent(shots=[{"title": "Wide shot", "duration_frames": 24, field: "value"}])


@pytest.mark.parametrize("count", [0, 51])
def test_proposal_shot_count_is_bounded(count):
    with pytest.raises(ValidationError, match="shots"):
        DirectorPlanContent(shots=[{"title": "Wide shot", "duration_frames": 24}] * count)


def test_destination_and_draft_match(reviewed_plan):
    with pytest.raises(ValidationError, match="Append plans"):
        reviewed_plan["content"]["scene"] = {"title": "Chase"}
        DirectorProposal(**reviewed_plan, source="deterministic")

    reviewed_plan["destination"] = {"mode": "new_scene"}
    proposal = DirectorProposal(**reviewed_plan, source="deterministic")
    assert proposal.content.scene.title == "Chase"
    assert [shot.title for shot in proposal.content.shots] == ["Wide shot", "Close-up"]

    del reviewed_plan["content"]["scene"]
    with pytest.raises(ValidationError, match="require a scene draft"):
        DirectorProposal(**reviewed_plan, source="deterministic")


@pytest.mark.parametrize("approval", [{}, {"approved": False}, {"approved": "true"}])
def test_apply_requires_explicit_boolean_approval(reviewed_plan, approval):
    with pytest.raises(ValidationError, match="approv"):
        DirectorApplyRequest(**reviewed_plan, idempotency_key="apply1", **approval)


def test_apply_requires_retry_key_and_revision(reviewed_plan):
    with pytest.raises(ValidationError, match="idempotency_key"):
        DirectorApplyRequest(**reviewed_plan, approved=True)

    request = DirectorApplyRequest(**reviewed_plan, approved=True, idempotency_key="apply1")
    assert DirectorApplyRequest.model_validate_json(request.model_dump_json()) == request

    del reviewed_plan["destination_revision"]
    with pytest.raises(ValidationError, match="destination_revision"):
        DirectorApplyRequest(**reviewed_plan, approved=True, idempotency_key="apply1")
