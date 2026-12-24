import json

import pytest
from pydantic import ValidationError

from app.core.config import Settings
from app.services.director_planning import DirectorPlanRequest
from app.services.director_providers import (
    MAX_RESPONSE_BYTES,
    DirectorProviderUnavailable,
    InvalidDirectorResponse,
    build_director_planner,
)


def planning_request(mode="append_shots", brief="A quiet arrival"):
    destination = {"mode": mode}
    if mode == "append_shots":
        destination["scene_id"] = "private-scene"
    return DirectorPlanRequest(
        brief=brief,
        scope={"project_id": "private-project", "season_id": "private-season", "episode_id": "private-episode"},
        destination=destination,
    )


def model_settings(url, **options):
    return Settings(
        director_provider="chat-completions",
        director_provider_url=url,
        director_provider_model="fixture-model",
        **options,
    )


def encode_reply(content):
    return json.dumps({"choices": [{"message": {"content": json.dumps(content)}}]}).encode()


@pytest.mark.parametrize("mode", ["append_shots", "new_scene"])
def test_default_planner_generates_local_draft(mode, model_endpoint):
    _, requests, _ = model_endpoint
    request = planning_request(mode)
    planner = build_director_planner(Settings(director_provider="deterministic"))
    proposal = planner(request, "revision")
    assert proposal.source == "deterministic"
    assert proposal == planner(request, "revision")
    assert proposal.content.shots[0].action == request.brief
    assert (proposal.content.scene is not None) == (mode == "new_scene")
    assert proposal.content.shots[0].framing == (
        "Wide establishing shot" if mode == "new_scene" else "Medium shot"
    )
    assert proposal.content.shots[0].camera_movement == "Locked-off camera"
    assert requests == []


def test_model_integration_sends_only_brief_and_destination_mode(model_endpoint):
    url, requests, reply = model_endpoint
    reply["body"] = encode_reply({"shots": [{
        "title": "Arrival",
        "duration_frames": 96,
        "framing": "Wide shot from the doorway",
        "camera_movement": "Slow push-in toward the arriving subject",
        "character_placement": "Mina enters from frame left.",
        "action": "Mina stops at the threshold.",
        "dialogue": "Mina: Is anyone home?",
        "emotion": "Tentative, nearly whispered.",
    }, {
        "title": "Empty hallway",
        "action": "Hold on the empty hallway.",
        "duration_frames": 24,
        "framing": "Close-up",
        "camera_movement": "Locked-off camera",
    }]})
    request = planning_request()
    planner = build_director_planner(model_settings(url, director_provider_api_key="fixture-token"))
    proposal = planner(request, "private-revision")

    assert proposal.source == "model"
    assert proposal.scope == request.scope
    assert proposal.destination == request.destination
    assert proposal.destination_revision == "private-revision"
    shot = proposal.content.shots[0]
    assert [shot.duration_frames for shot in proposal.content.shots] == [96, 24]
    assert shot.character_placement == "Mina enters from frame left."
    assert shot.action == "Mina stops at the threshold."
    assert shot.dialogue == "Mina: Is anyone home?"
    assert shot.emotion == "Tentative, nearly whispered."
    assert proposal.content.shots[1].character_placement == ""
    assert proposal.content.shots[1].dialogue == ""
    assert proposal.content.shots[1].emotion == ""
    assert shot.framing == "Wide shot from the doorway"
    assert shot.camera_movement == "Slow push-in toward the arriving subject"
    path, authorization, body = requests[0]
    assert path == "/chat/completions"
    assert authorization == "Bearer fixture-token"
    assert body["model"] == "fixture-model"
    assert json.loads(body["messages"][1]["content"]) == {
        "brief": request.brief, "destination": "append_shots",
    }
    assert "private-" not in json.dumps(body)


@pytest.mark.parametrize("content", [
    {"shots": []},
    {"shots": [{"title": "Arrival", "duration_frames": "96"}]},
    {"shots": [{"title": "Arrival", "duration_frames": 96}], "approved": True},
    {"shots": [{"title": "Arrival", "duration_frames": 96}], "scene": {"title": "Wrong destination"}},
])
def test_model_rejects_invalid_output(model_endpoint, content):
    url, _, reply = model_endpoint
    for shot in content["shots"]:
        shot.update(framing="Wide shot", camera_movement="Locked-off camera", action="Hold on the doorway.")
    reply["body"] = encode_reply(content)
    with pytest.raises(InvalidDirectorResponse):
        build_director_planner(model_settings(url))(planning_request(), "revision")


def test_model_response_has_size_limit(model_endpoint):
    url, _, reply = model_endpoint
    reply["body"] = b" " * (MAX_RESPONSE_BYTES + 1)
    with pytest.raises(InvalidDirectorResponse):
        build_director_planner(model_settings(url))(planning_request(), "revision")


@pytest.mark.parametrize("status, error", [(307, DirectorProviderUnavailable), (503, DirectorProviderUnavailable), (200, InvalidDirectorResponse)])
def test_errors_and_opt_in_fallback(model_endpoint, status, error):
    url, requests, reply = model_endpoint
    reply["status"] = status
    reply["headers"] = {"Location": "/redirected"}
    with pytest.raises(error):
        build_director_planner(model_settings(url))(planning_request(), "revision")
    fallback = build_director_planner(model_settings(url, director_provider_fallback=True))
    assert fallback(planning_request(), "revision").source == "deterministic"
    assert [request[0] for request in requests] == ["/chat/completions", "/chat/completions"]


@pytest.mark.parametrize("url", ["http://example.com/api", "https://user@example.com/api", "https://example.com/api?key=secret"])
def test_director_endpoint_rejects_unsafe_configuration(url):
    with pytest.raises(ValidationError, match="HTTPS director provider"):
        model_settings(url)


@pytest.mark.parametrize(("brief", "framing", "movement"), [
    ("EXTREME CLOSE-UP. Slow push-in.", "Extreme close-up", "Slow push-in"),
    ("Start with a medium wide shot, then the camera pans left.", "Medium wide shot", "Camera pans left"),
    ("Avoid a close-up; use a two-shot. No handheld camera.", "Two-shot", "Locked-off camera"),
    ("A runner tracks a flying kite and turns left.", "Medium shot", "Locked-off camera"),
])
def test_local_camera_recommendation_follows_brief(brief, framing, movement):
    planner = build_director_planner(Settings(director_provider="deterministic"))
    shot = planner(planning_request(brief=brief), "revision").content.shots[0]
    assert (shot.framing, shot.camera_movement) == (framing, movement)


@pytest.mark.parametrize("empty_field", ["framing", "camera_movement", "action"])
def test_incomplete_model_direction_obeys_fallback_setting(model_endpoint, empty_field):
    url, _, reply = model_endpoint
    shot = {
        "title": "Arrival",
        "duration_frames": 96,
        "framing": "Wide shot",
        "camera_movement": "Locked-off camera",
        "action": "Hold on the doorway.",
    }
    shot[empty_field] = "  "
    reply["body"] = encode_reply({"shots": [shot]})
    request = planning_request(brief="Close-up with a slow push-in.")
    with pytest.raises(InvalidDirectorResponse):
        build_director_planner(model_settings(url))(request, "revision")

    planner = build_director_planner(model_settings(url, director_provider_fallback=True))
    fallback = planner(request, "revision")
    assert fallback.source == "deterministic"
    assert fallback.content.shots[0].framing == "Close-up"
    assert fallback.content.shots[0].camera_movement == "Slow push-in"

@pytest.mark.parametrize(("brief", "frames"), [
    ("A quiet arrival", 72),
    ("A quick cut to the doorway", 24),
    ("A lingering shot by the window", 120),
    ("A quick cut. Hold for 1.5 seconds.", 36),
    ("Shot duration: 25 frames", 25),
    ("Hold the shot for 0.0625 seconds", 2),
    ("Hold for 0.01 seconds", 1),
    ("Hold for 0 frames. Shot duration: 18 frames.", 18),
    ("Hold for 200000 frames", 100000),
    ("Hold for -2 seconds", 72),
    ("Three seconds later, the door closes", 72),
])
def test_local_draft_recommends_duration(brief, frames):
    planner = build_director_planner(Settings(director_provider="deterministic"))
    proposal = planner(planning_request(brief=brief), "revision")
    assert proposal.content.shots[0].duration_frames == frames


@pytest.mark.parametrize(("brief", "placement", "action"), [
    (
        "Wide shot.\nBlocking: Mina enters from frame left.\nAction: Mina stops.\n"
        "Placement: Jo waits in the background.\nAction: Jo waves.",
        "Mina enters from frame left.\nJo waits in the background.",
        "Mina stops.\nJo waves.",
    ),
    (
        "character placement: Frame left.\r\nMina opens the door.",
        "Frame left.",
        "Mina opens the door.",
    ),
    (
        "Blocking: Empty frame.",
        "Empty frame.",
        "Hold on the described staging until the next story beat.",
    ),
])
def test_local_staging_separates_placement_and_action(brief, placement, action):
    planner = build_director_planner(Settings(director_provider="deterministic"))
    shot = planner(planning_request(brief=brief), "revision").content.shots[0]
    assert shot.character_placement == placement
    assert shot.action == action


def test_local_staging_bounds_placement_and_keeps_action():
    brief = f"Placement: {'x' * 5100}\nAction: Hold."
    planner = build_director_planner(Settings(director_provider="deterministic"))
    shot = planner(planning_request(brief=brief), "revision").content.shots[0]
    assert shot.character_placement == "x" * 5000
    assert shot.action == "Hold."


def test_local_dialogue_and_emotion_are_separate_from_action():
    brief = (
        "A long hallway.\r\nDialogue: Mina: Hold for 8 seconds.\r\n"
        "Emotion: Mina is cautious.\r\nDialogue: Jo: Take a close-up.\r\n"
        "Emotion: Jo sounds distracted."
    )
    planner = build_director_planner(Settings(director_provider="deterministic"))
    shot = planner(planning_request(brief=brief), "revision").content.shots[0]
    assert shot.dialogue == "Mina: Hold for 8 seconds.\nJo: Take a close-up."
    assert shot.emotion == "Mina is cautious.\nJo sounds distracted."
    assert shot.action == "A long hallway."
    assert shot.framing == "Medium shot"
    assert shot.duration_frames == 72


def test_local_silent_shot_leaves_dialogue_and_emotion_empty():
    planner = build_director_planner(Settings(director_provider="deterministic"))
    shot = planner(planning_request(brief="Action: Show the empty road.\nDialogue:\nEmotion:"), "revision").content.shots[0]
    assert shot.action == "Show the empty road."
    assert shot.dialogue == ""
    assert shot.emotion == ""


def test_local_emotional_direction_respects_existing_bounds():
    planner = build_director_planner(Settings(director_provider="deterministic"))
    shot = planner(planning_request(brief=f"Emotion: {'x' * 5100}"), "revision").content.shots[0]
    assert shot.emotion == "x" * 5000
    assert shot.dialogue == ""
