"""Read-only animation proposals for a storyboard layer."""

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.v1.visual_layer_keyframes import scope
from app.api.v1.visual_layers import router as visual_layers_router
from app.database.models import VisualLayer, VisualLayerKeyframe
from app.services.animation_interpolation import FIELDS, interpolate
from app.services.animation_planning import (
    AnimationPlan,
    PlannedKeyframe,
    PlanningContext,
    UnsupportedInstruction,
    plan_animation,
)

router = APIRouter(prefix=visual_layers_router.prefix, tags=["Animation Plans"])


class AnimationPlanRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)

    instruction: str = Field(min_length=1, max_length=1000)
    start_frame: int = Field(default=0, ge=0)


@router.post(
    "/{layer_id}/animation-plans",
    response_model=AnimationPlan,
    responses={404: {"description": "Storyboard frame or layer not found"}},
)
def propose_animation_plan(
    project_id: str,
    season_id: str,
    episode_id: str,
    scene_id: str,
    shot_id: str,
    frame_id: str,
    layer_id: str,
    payload: AnimationPlanRequest,
    request: Request,
) -> AnimationPlan:
    """Propose keyframes from the layer's saved transform at the requested frame."""
    with Session(request.app.state.engine) as db:
        frame = scope(db, project_id, season_id, episode_id, scene_id, shot_id, frame_id, layer_id)
        if payload.start_frame >= frame.hold_frames:
            raise HTTPException(422, "Starting frame falls outside the storyboard hold")

        layer = db.get(VisualLayer, layer_id)
        points = db.scalars(
            select(VisualLayerKeyframe).where(VisualLayerKeyframe.visual_layer_id == layer_id)
        ).all()
        transform = interpolate(points, payload.start_frame) if points else layer
        try:
            context = PlanningContext(
                layer_id=layer_id,
                hold_frames=frame.hold_frames,
                initial=PlannedKeyframe(
                    frame_offset=payload.start_frame,
                    **{field: getattr(transform, field) for field in FIELDS},
                ),
            )
        except ValidationError as exc:
            raise HTTPException(422, "Saved layer transform or storyboard timing is invalid") from exc

    try:
        return plan_animation(payload.instruction, context)
    except UnsupportedInstruction as exc:
        raise HTTPException(422, str(exc)) from exc
    except ValidationError as exc:
        raise HTTPException(422, "Plan extends beyond the storyboard hold") from exc
