"""Seed or verify a disposable Vantora project across installer/source revisions.

Run in each revision's backend directory with its test dependencies installed.
The caller must use a new explicit fixture directory; never point at user data.
"""
import argparse
import hashlib
import io
import json
import os
import sqlite3
import sys
import wave
from contextlib import closing
from pathlib import Path


def digest(data):
    return hashlib.sha256(data).hexdigest()


def snapshot(root):
    # Inspect logical rows rather than SQLite journal/page layout.
    with closing(sqlite3.connect((root / "studio.db").as_uri() + "?mode=ro", uri=True)) as db:
        assert db.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
        assert db.execute("PRAGMA foreign_key_check").fetchall() == []
        tables = db.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()
        rows = {}
        for (table,) in tables:
            quoted = '"' + table.replace('"', '""') + '"'
            contents = db.execute(f"SELECT * FROM {quoted}").fetchall()
            rows[table] = digest(json.dumps(sorted(contents, key=repr)).encode())
    assets = {p.relative_to(root).as_posix(): digest(p.read_bytes())
              for folder in ("assets", "audio", "character-references")
              for p in (root / folder).rglob("*") if p.is_file()}
    assert len(assets) == 3, "QA project must contain artwork, audio, and a reference image"
    return {"tables": rows, "assets": assets}


def seed(client):
    from PIL import Image

    def post(path, body):
        response = client.post(path, json=body)
        assert response.status_code == 201, (path, response.text)
        return response.json()["id"]

    base = "/api/v1/projects"
    project = base + "/" + post(base, {"name": "QA upgrade project", "project_type": "anime"})
    season = project + "/seasons/" + post(project + "/seasons", {"number": 1, "title": "QA season"})
    episode = season + "/episodes/" + post(season + "/episodes", {"number": 1, "title": "QA episode"})
    scene = episode + "/scenes/" + post(episode + "/scenes", {"number": 1, "title": "QA scene"})
    shot = scene + "/shots/" + post(scene + "/shots", {"number": 1, "title": "QA shot", "duration_frames": 48})
    frames = shot + "/storyboard-frames"
    frame = frames + "/" + post(frames, {"number": 1, "title": "QA frame", "hold_frames": 48})
    image = io.BytesIO()
    Image.new("RGBA", (32, 32), (30, 100, 170, 255)).save(image, format="PNG")
    assets = project + "/assets"
    upload = client.post(assets + "?category=character", content=image.getvalue(),
                         headers={"Content-Type": "image/png", "X-Filename": "qa-art.png"})
    assert upload.status_code == 201, upload.text
    asset = assets + "/" + upload.json()["id"]
    characters = project + "/characters"
    character_id = post(characters, {"name": "QA hero", "role": "lead", "continuity_notes": "Blue coat"})
    references = characters + "/" + character_id + "/references"
    reference = client.post(references, content=image.getvalue(),
                            headers={"Content-Type": "image/png", "X-Filename": "qa-reference.png"})
    assert reference.status_code == 201, reference.text
    audio = io.BytesIO()
    with wave.open(audio, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(8000)
        wav.writeframes(b"\x00\x00" * 8000)
    audio_assets = project + "/audio-assets"
    sound = client.post(audio_assets + "?category=sound_effect", content=audio.getvalue(),
                        headers={"Content-Type": "audio/wav", "X-Filename": "qa-audio.wav"})
    assert sound.status_code == 201, sound.text
    clips = shot + "/audio-clips"
    post(clips, {"audio_asset_id": sound.json()["id"], "start_frame": 5, "duration_frames": 24, "volume": 0.5})
    layers = frame + "/layers"
    layer = layers + "/" + post(layers, {"asset_id": upload.json()["id"], "name": "QA layer", "layer_order": 0})
    for path in (frame + "/keyframes", layer + "/keyframes"):
        post(path, {"frame_offset": 0, "position_x": -25})
        post(path, {"frame_offset": 47, "position_x": 400})
    return [base, project, project + "/seasons", season + "/episodes", episode + "/scenes",
            scene + "/shots", frames, frame + "/keyframes", assets, asset + "/image", layers, layer + "/keyframes",
            characters, references, references + "/" + reference.json()["id"] + "/image",
            audio_assets, audio_assets + "/" + sound.json()["id"] + "/file", clips]


def read_api(client, paths):
    results = {}
    for path in paths:
        response = client.get(path)
        assert response.status_code == 200, (path, response.text)
        results[path] = digest(response.content) if path.endswith(("/image", "/file")) else response.json()
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("seed", "verify"))
    parser.add_argument("--data-root", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args()
    root, manifest = args.data_root.resolve(), args.manifest.resolve()
    # Guard both the seed and verify modes against accidental user-data use.
    assert root.name == "vantora-upgrade-fixture", "Use the dedicated disposable fixture folder name"
    assert root != manifest.parent and root not in manifest.parents, "Manifest must be outside the fixture"
    if args.mode == "seed":
        assert not root.exists() and not manifest.exists(), "Fixture and manifest must be new"
    else:
        assert (root / "studio.db").is_file() and manifest.is_file(), "Seed fixture missing"
    os.environ["STUDIO_DATA_ROOT"] = str(root)
    # Load the backend from the caller's selected revision, not this script's directory.
    sys.path.insert(0, str(Path.cwd()))
    from alembic import command
    from alembic.config import Config
    from fastapi.testclient import TestClient
    from app.core.config import Settings
    from app.main import create_app

    if args.mode == "verify":
        original = json.loads(manifest.read_text(encoding="utf-8"))
        assert snapshot(root) == original["snapshot"], "Installation changed existing data or media"
    command.upgrade(Config("alembic.ini"), "head")
    with TestClient(create_app(Settings(data_root=root))) as client:
        paths = seed(client) if args.mode == "seed" else list(original["api"])
        api = read_api(client, paths)
    current = {"snapshot": snapshot(root), "api": api}
    if args.mode == "seed":
        with manifest.open("x", encoding="utf-8") as output:
            json.dump(current, output, indent=2)
        print(f"Seeded {len(api)} legacy API reads, {len(current['snapshot']['tables'])} tables and three real media files.")
    else:
        assert current["api"] == original["api"], "Candidate changed legacy API data"
        assert current["snapshot"]["assets"] == original["snapshot"]["assets"], "Candidate changed media"
        old_tables = original["snapshot"]["tables"]
        new_tables = current["snapshot"]["tables"]
        assert set(new_tables) == set(old_tables) | {"director_applications"}
        assert all(new_tables[name] == value for name, value in old_tables.items() if name != "alembic_version")
        assert new_tables["director_applications"] == digest(json.dumps([]).encode())
        with closing(sqlite3.connect(root / "studio.db")) as db:
            assert db.execute("SELECT version_num FROM alembic_version").fetchall() == [("0018_director_applications",)]
        print(f"PASS: {len(api)} legacy API reads, {len(old_tables)-1} legacy data tables and three media files unchanged; "
              "Director receipt table empty and migration, integrity and foreign keys valid.")


if __name__ == "__main__":
    main()
