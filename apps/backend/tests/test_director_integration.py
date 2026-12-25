from io import BytesIO

from fastapi.testclient import TestClient
from PIL import Image

from app.core.config import Settings
from app.database.engine import build_engine
from app.database.models import Base
from app.main import create_app


def created(client, url, payload):
    response = client.post(url, json=payload)
    assert response.status_code == 201, response.text
    return response.json()


def test_director_shot_works_with_legacy_storyboard_and_animation_after_restart(tmp_path):
    settings = Settings(data_root=tmp_path, director_provider="deterministic")
    engine = build_engine(tmp_path)
    Base.metadata.create_all(engine)
    engine.dispose()
    with TestClient(create_app(settings)) as client:
        project = created(client, "/api/v1/projects", {"name": "Integration"})
        project_url = f"/api/v1/projects/{project['id']}"
        season = created(client, project_url + "/seasons", {"number": 1, "title": "Season"})
        season_url = f"{project_url}/seasons/{season['id']}"
        episode = created(client, season_url + "/episodes", {"number": 1, "title": "Episode"})
        scenes = f"{season_url}/episodes/{episode['id']}/scenes"
        original = created(client, scenes, {"number": 1, "title": "Original scene"})
        original_shots = f"{scenes}/{original['id']}/shots"
        old_shot = created(client, original_shots, {"number": 1, "title": "Original shot"})
        previous_frames = f"{original_shots}/{old_shot['id']}/storyboard-frames"
        old_frame = created(client, previous_frames, {"number": 1, "title": "Original frame"})
        request = {
            "scope": {"project_id": project["id"], "season_id": season["id"], "episode_id": episode["id"]},
            "destination": {"mode": "new_scene"},
            "brief": "Close-up. Hold for 2 seconds.\nAction: Mina opens the door.\nDialogue: Mina: Hello.",
        }
        response = client.post("/api/v1/director/proposals", json=request)
        assert response.status_code == 200, response.text
        proposal = response.json()
        proposal.pop("source")
        payload = {**proposal, "approved": True, "idempotency_key": "integration-review"}
        response = client.post("/api/v1/director/apply", json=payload)
        assert response.status_code == 200, response.text
        applied = response.json()
        shot_url = f"{scenes}/{applied['scene_id']}/shots/{applied['shot_ids'][0]}"
        shot = client.get(shot_url).json()
        assert shot["duration_frames"] == 48
        assert "Framing: Close-up" in shot["camera"]
        assert "Dialogue: Mina: Hello." in shot["action"]
        updated = client.patch(shot_url, json={"title": "Arrival close-up", "status": "planned"})
        assert updated.status_code == 200, updated.text
        saved_shot = updated.json()

        frames_url = f"{shot_url}/storyboard-frames"
        assert client.get(frames_url).json() == []
        frame = created(client, frames_url, {"number": 1, "title": "Arrival", "hold_frames": 48})
        frame_url = f"{frames_url}/{frame['id']}"
        key = created(client, frame_url + "/keyframes", {"frame_offset": 0, "position_x": 20})
        updated_frame = client.patch(frame_url, json={"camera_notes": "Follow the doorway"})
        assert updated_frame.status_code == 200
        saved_frame = updated_frame.json()

        image = BytesIO()
        Image.new("RGB", (16, 16), (20, 40, 60)).save(image, format="PNG")
        asset_response = client.post(project_url + "/assets?category=concept", content=image.getvalue(),
                                     headers={"Content-Type": "image/png", "X-Filename": "arrival.png"})
        assert asset_response.status_code == 201, asset_response.text
        asset = asset_response.json()
        layer = created(client, frame_url + "/layers", {"asset_id": asset["id"], "name": "Arrival art", "layer_order": 0})
        layer_url = f"{frame_url}/layers/{layer['id']}"
        animation = client.post(layer_url + "/animation-plans", json={"instruction": "hold for 1 frame"})
        assert animation.status_code == 200, animation.text
        assert client.get(layer_url + "/keyframes").json() == []
        layer_key = created(client, layer_url + "/keyframes", {"frame_offset": 10, "position_x": 30})
        assert client.get(previous_frames).json() == [old_frame]
        assert client.get(original_shots).json() == [old_shot]
        assert client.get(scenes + "/" + original["id"]).json() == original

    with TestClient(create_app(settings)) as reopened:
        assert reopened.post("/api/v1/director/apply", json=payload).json() == applied
        assert reopened.get(shot_url).json() == saved_shot
        assert reopened.get(frames_url).json() == [saved_frame]
        assert reopened.get(frame_url + "/keyframes").json() == [key]
        assert reopened.get(frame_url + "/layers").json() == [layer]
        assert reopened.get(layer_url + "/keyframes").json() == [layer_key]
        assert reopened.get(project_url + f"/assets/{asset['id']}/image").content == image.getvalue()
        assert reopened.get(previous_frames).json() == [old_frame]


def test_concurrent_approvals_create_only_one_scene(tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    settings = Settings(data_root=tmp_path, director_provider="deterministic")
    engine = build_engine(tmp_path)
    Base.metadata.create_all(engine)
    engine.dispose()
    with TestClient(create_app(settings)) as client:
        project = created(client, "/api/v1/projects", {"name": "Concurrent"})
        project_url = f"/api/v1/projects/{project['id']}"
        season = created(client, project_url + "/seasons", {"number": 1, "title": "Season"})
        season_url = f"{project_url}/seasons/{season['id']}"
        episode = created(client, season_url + "/episodes", {"number": 1, "title": "Episode"})
        scenes_url = f"{season_url}/episodes/{episode['id']}/scenes"
        request = {
            "scope": {"project_id": project["id"], "season_id": season["id"], "episode_id": episode["id"]},
            "destination": {"mode": "new_scene"},
            "brief": "A quiet opening.",
        }
        proposal = client.post("/api/v1/director/proposals", json=request).json()
        proposal.pop("source")
        payload = {**proposal, "approved": True, "idempotency_key": "concurrent"}
        barrier = Barrier(2)
        def apply():
            barrier.wait(timeout=5)
            return client.post("/api/v1/director/apply", json=payload)
        with ThreadPoolExecutor(max_workers=2) as workers:
            results = list(workers.map(lambda _: apply(), range(2)))
        assert [response.status_code for response in results] == [200, 200]
        assert results[0].json() == results[1].json()
        assert len(client.get(scenes_url).json()) == 1
        assert client.post("/api/v1/director/apply", json={**payload, "idempotency_key": "other"}).status_code == 409
