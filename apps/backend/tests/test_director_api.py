"""Director proposals must be scoped and leave production records intact."""

from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.core.config import Settings
from app.database.models import Base, Episode, Project, Season
from app.main import create_app
from app.services.director_providers import DirectorProviderUnavailable, InvalidDirectorResponse


@pytest.fixture
def client(tmp_path):
    app = create_app(Settings(data_root=tmp_path, director_provider="deterministic"))
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    now = datetime.now(timezone.utc)
    with Session(engine) as db:
        for index in (1, 2):
            db.add(Project(id=f"p{index}", name="QA", description="", project_type="anime", created_at=now, updated_at=now))
            db.add(Season(id=f"s{index}", project_id=f"p{index}", number=1, title="Season", description="", created_at=now, updated_at=now))
            db.add(Episode(id=f"e{index}", season_id=f"s{index}", number=1, title="Episode", synopsis="", created_at=now, updated_at=now))
        db.commit()
    with TestClient(app) as test_client:
        app.state.engine.dispose()
        app.state.engine = engine
        yield test_client


DIRECTOR = "/api/v1/director/proposals"
SCENES = "/api/v1/projects/p1/seasons/s1/episodes/e1/scenes"


def plan_request(**destination):
    return {
        "scope": {"project_id": "p1", "season_id": "s1", "episode_id": "e1"},
        "destination": destination,
        "brief": "A quiet arrival.\nHold for 1.5 seconds.",
    }


def test_proposal_preserves_scene_and_shot_records(client):
    new_scene = plan_request(mode="new_scene")
    original = client.post(DIRECTOR, json=new_scene).json()
    assert original["source"] == "deterministic"
    assert original["content"]["scene"]["title"].startswith("A quiet arrival")
    assert original["content"]["shots"][0]["duration_frames"] == 36
    assert client.get(SCENES).json() == []

    scene = client.post(SCENES, json={"number": 1, "title": "Existing scene"}).json()
    shots = f"{SCENES}/{scene['id']}/shots"
    shot = client.post(shots, json={"number": 1, "title": "Existing shot"}).json()
    append_request = plan_request(mode="append_shots", scene_id=scene["id"])
    proposal = client.post(DIRECTOR, json=append_request).json()
    assert proposal["content"]["scene"] is None
    assert client.post(DIRECTOR, json=append_request).json() == proposal
    assert client.get(SCENES).json() == [scene]
    assert client.get(shots).json() == [shot]
    assert client.post(DIRECTOR, json=new_scene).json()["destination_revision"] != original["destination_revision"]
    client.patch(f"{shots}/{shot['id']}", json={"title": "Changed"})
    assert client.post(DIRECTOR, json=append_request).json()["destination_revision"] != proposal["destination_revision"]


def test_scope_and_invalid_input_are_rejected_before_planner(client):
    foreign = "/api/v1/projects/p2/seasons/s2/episodes/e2/scenes"
    scene = client.post(foreign, json={"number": 1, "title": "Foreign"}).json()
    payload = plan_request(mode="append_shots", scene_id=scene["id"])
    assert client.post(DIRECTOR, json=payload).status_code == 404
    payload["destination"] = {"mode": "new_scene"}
    payload["scope"]["episode_id"] = "e2"
    assert client.post(DIRECTOR, json=payload).status_code == 404
    payload["brief"] = " "
    assert client.post(DIRECTOR, json=payload).status_code == 422


@pytest.mark.parametrize(("error", "status"), [
    (DirectorProviderUnavailable, 503),
    (InvalidDirectorResponse, 502),
])
def test_provider_failure_returns_recoverable_response(client, error, status):
    def unavailable(*args):
        raise error("Director provider error")

    client.app.state.director_planner = unavailable
    response = client.post(DIRECTOR, json=plan_request(mode="new_scene"))
    assert response.status_code == status
    assert response.json() == {"detail": "Director provider error"}
    assert client.get(SCENES).json() == []


def test_approved_apply_is_atomic_and_idempotent(client):
    proposal = client.post(DIRECTOR, json=plan_request(mode="new_scene")).json()
    proposal.pop("source")
    proposal["content"]["shots"][0]["title"] = "Edited shot"
    proposal["content"]["shots"][0]["dialogue"] = "Mina: Hello."
    payload = {**proposal, "approved": True, "idempotency_key": "review-1"}
    endpoint = "/api/v1/director/apply"
    assert client.post(endpoint, json={**payload, "approved": False}).status_code == 422
    oversized = {**payload, "content": {**payload["content"], "shots": [
        payload["content"]["shots"][0],
        {**payload["content"]["shots"][0], "action": "x" * 10000},
    ]}}
    assert client.post(endpoint, json=oversized).status_code == 422
    assert client.get(SCENES).json() == []

    result = client.post(endpoint, json=payload)
    assert result.status_code == 200, result.text
    assert client.post(endpoint, json=payload).json() == result.json()
    changed = {**payload, "content": {**payload["content"], "shots": [
        {**payload["content"]["shots"][0], "title": "Different approved request"},
    ]}}
    assert client.post(endpoint, json=changed).status_code == 409
    assert client.post(endpoint, json={**payload, "idempotency_key": "review-2"}).status_code == 409
    scenes = client.get(SCENES).json()
    assert len(scenes) == 1
    shots = client.get(f"{SCENES}/{scenes[0]['id']}/shots").json()
    assert len(shots) == 1
    assert shots[0]["title"] == "Edited shot"
    assert "Dialogue: Mina: Hello." in shots[0]["action"]


def test_append_preserves_existing_shot(client):
    scene = client.post(SCENES, json={"number": 1, "title": "Existing"}).json()
    path = f"{SCENES}/{scene['id']}/shots"
    existing = client.post(path, json={"number": 4, "title": "Existing shot"}).json()
    proposal = client.post(DIRECTOR, json=plan_request(mode="append_shots", scene_id=scene["id"])).json()
    proposal.pop("source")
    endpoint = "/api/v1/director/apply"
    result = client.post(endpoint, json={**proposal, "approved": True, "idempotency_key": "append"})
    assert result.status_code == 200, result.text
    shots = client.get(path).json()
    assert shots[0] == existing
    assert shots[1]["number"] == 5
