"""Planning and approved application for a Director destination within an episode."""

import hashlib
import json
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Request
from sqlalchemy import func, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.v1.scenes import scoped
from app.database.models import DirectorApplication, Scene, Shot
from app.services.director_planning import DirectorApplyRequest, DirectorApplyResult, DirectorPlanRequest, DirectorProposal
from app.services.director_providers import DirectorProviderUnavailable, InvalidDirectorResponse

router = APIRouter(prefix="/director", tags=["Director"])


def destination_snapshot(db, payload):
    scope = payload.scope
    destination = payload.destination
    scene_id = destination.scene_id if destination.mode == "append_shots" else None
    scene = scoped(db, scope.project_id, scope.season_id, scope.episode_id, scene_id)
    snapshot = []
    if scene is not None:
        snapshot.append((scene.id, scene.number, scene.updated_at.isoformat()))
        rows = db.execute(
            select(Shot.id, Shot.number, Shot.updated_at)
            .where(Shot.scene_id == scene.id).order_by(Shot.id)
        )
    else:
        rows = db.execute(
            select(Scene.id, Scene.number, Scene.updated_at)
            .where(Scene.episode_id == scope.episode_id).order_by(Scene.id)
        )
    snapshot.extend((row.id, row.number, row.updated_at.isoformat()) for row in rows)
    revision = hashlib.sha256(json.dumps([
        scope.model_dump(), destination.model_dump(), snapshot
    ]).encode("utf-8")).hexdigest()
    return scene, revision


@router.post("/proposals", response_model=DirectorProposal)
def generate_proposal(payload: DirectorPlanRequest, request: Request):
    with Session(request.app.state.engine) as db:
        db.execute(text("BEGIN"))
        _, revision = destination_snapshot(db, payload)

    try:
        return request.app.state.director_planner(payload, revision)
    except DirectorProviderUnavailable as exc:
        raise HTTPException(503, str(exc)) from None
    except InvalidDirectorResponse as exc:
        raise HTTPException(502, str(exc)) from None


def combined_direction(*notes):
    return "\n".join(f"{label}: {value}" for label, value in notes if value.strip())


@router.post("/apply", response_model=DirectorApplyResult)
def apply_proposal(payload: DirectorApplyRequest, request: Request):
    scope = payload.scope
    digest = hashlib.sha256(payload.model_dump_json().encode("utf-8")).hexdigest()
    with Session(request.app.state.engine) as db:
        db.execute(text("BEGIN IMMEDIATE"))
        scoped(db, scope.project_id, scope.season_id, scope.episode_id)
        receipt = db.get(DirectorApplication, (scope.episode_id, payload.idempotency_key))
        if receipt:
            if receipt.request_digest != digest:
                raise HTTPException(409, "This approval key was already used for a different request.")
            return DirectorApplyResult.model_validate_json(receipt.result_json)

        scene, revision = destination_snapshot(db, payload)
        if revision != payload.destination_revision:
            raise HTTPException(409, "Destination changed. Generate a fresh proposal and review again.")

        now = datetime.now(timezone.utc)
        if scene is None:
            draft = payload.content.scene
            number = db.scalar(select(func.max(Scene.number)).where(Scene.episode_id == scope.episode_id)) or 0
            scene = Scene(id=str(uuid4()), episode_id=scope.episode_id, number=number + 1,
                          status="draft", created_at=now, updated_at=now, **draft.model_dump())
            db.add(scene)
            db.flush()
        number = db.scalar(select(func.max(Shot.number)).where(Shot.scene_id == scene.id)) or 0
        shot_ids = []
        for index, draft in enumerate(payload.content.shots, start=1):
            camera = combined_direction(("Framing", draft.framing), ("Movement", draft.camera_movement))
            action = combined_direction(("Placement", draft.character_placement), ("Action", draft.action),
                                        ("Dialogue", draft.dialogue), ("Emotion", draft.emotion))
            if len(camera) > 5000 or len(action) > 10000:
                raise HTTPException(422, "Combined camera or action notes exceed the existing shot field limit.")
            shot_id = str(uuid4())
            db.add(Shot(id=shot_id, scene_id=scene.id, number=number + index, title=draft.title,
                        description=draft.description, camera=camera, action=action,
                        duration_frames=draft.duration_frames, status="draft", created_at=now, updated_at=now))
            shot_ids.append(shot_id)
        result = DirectorApplyResult(scene_id=scene.id, shot_ids=shot_ids)
        db.add(DirectorApplication(episode_id=scope.episode_id, idempotency_key=payload.idempotency_key,
                                  request_digest=digest, result_json=result.model_dump_json()))
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            raise HTTPException(409, "Production records changed. Review a fresh proposal.") from None
        return result
