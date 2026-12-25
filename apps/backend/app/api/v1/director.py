"""Read-only planning for a Director destination within an episode."""

import hashlib
import json

from fastapi import APIRouter, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.v1.scenes import scoped
from app.database.models import Scene, Shot
from app.services.director_planning import DirectorPlanRequest, DirectorProposal
from app.services.director_providers import DirectorProviderUnavailable, InvalidDirectorResponse

router = APIRouter(prefix="/director", tags=["Director"])


@router.post("/proposals", response_model=DirectorProposal)
def generate_proposal(payload: DirectorPlanRequest, request: Request):
    scope = payload.scope
    destination = payload.destination
    with Session(request.app.state.engine) as db:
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

    try:
        return request.app.state.director_planner(payload, revision)
    except DirectorProviderUnavailable as exc:
        raise HTTPException(503, str(exc)) from None
    except InvalidDirectorResponse as exc:
        raise HTTPException(502, str(exc)) from None
