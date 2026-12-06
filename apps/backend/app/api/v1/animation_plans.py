"""Generate and apply animation proposals for a storyboard layer."""

from datetime import datetime, timezone
from typing import Literal, Self
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.api.v1.visual_layer_keyframes import KeyframeOut, commit, scope
from app.api.v1.visual_layers import router as visual_layers_router
from app.database.models import VisualLayer, VisualLayerKeyframe
from app.services.animation_interpolation import FIELDS, interpolate
from app.services.animation_planning import (
    AnimationPlan,
    PlannedKeyframe,
    PlanningContext,
    UnsupportedInstruction,
)
from app.services.animation_providers import InvalidProviderPlan, ProviderUnavailable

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
        return request.app.state.animation_planner(payload.instruction, context)
    except UnsupportedInstruction as exc:
        raise HTTPException(422, str(exc)) from exc
    except ValidationError as exc:
        if any(error["loc"] in {("position_x",), ("position_y",)} for error in exc.errors()):
            raise HTTPException(422, "Movement would take the layer outside the supported position range") from exc
        raise HTTPException(422, "Plan extends beyond the storyboard hold") from exc
    except ProviderUnavailable as exc:
        raise HTTPException(503, str(exc)) from exc
    except InvalidProviderPlan as exc:
        raise HTTPException(502, str(exc)) from exc


class RangeKeyframe(PlannedKeyframe):
    id: str | None = Field(default=None, min_length=1, max_length=36)


class ApplyAnimationPlan(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    approved: Literal[True]
    replace_existing: bool = False
    start_frame: int = Field(ge=0)
    end_frame: int = Field(ge=0)
    expected: list[RangeKeyframe] = Field(default_factory=list, max_length=100000)
    keyframes: list[RangeKeyframe] = Field(max_length=100000)

    @model_validator(mode="after")
    def check_range(self) -> Self:
        if self.start_frame > self.end_frame:
            raise ValueError("Start frame must come before or equal to end frame")
        if any(point.id is None for point in self.expected):
            raise ValueError("Existing keyframes must include their IDs")
        for points in (self.expected, self.keyframes):
            offsets = [point.frame_offset for point in points]
            if any(offset < self.start_frame or offset > self.end_frame for offset in offsets):
                raise ValueError("Keyframes must be within the selected range")
            if len(offsets) != len(set(offsets)):
                raise ValueError("Keyframe offsets must be unique")
        return self


@router.post("/{layer_id}/animation-plans/apply", response_model=list[KeyframeOut])
def apply_animation_plan(
    project_id: str,
    season_id: str,
    episode_id: str,
    scene_id: str,
    shot_id: str,
    frame_id: str,
    layer_id: str,
    payload: ApplyAnimationPlan,
    request: Request,
) -> list[KeyframeOut]:
    """Update only the reviewed range, and reject any changes made since review."""
    with Session(request.app.state.engine) as db:
        # Acquire SQLite's write reservation before reading the conflict snapshot.
        db.execute(text("BEGIN IMMEDIATE"))
        frame = scope(db, project_id, season_id, episode_id, scene_id, shot_id, frame_id, layer_id)
        if payload.end_frame >= frame.hold_frames:
            raise HTTPException(422, "Selected range falls outside the storyboard hold")

        query = (
            select(VisualLayerKeyframe)
            .where(VisualLayerKeyframe.visual_layer_id == layer_id)
            .order_by(VisualLayerKeyframe.frame_offset)
        )
        existing = db.scalars(query).all()
        in_range = {
            item.frame_offset: item for item in existing
            if payload.start_frame <= item.frame_offset <= payload.end_frame
        }
        expected = {item.frame_offset: item.model_dump() for item in payload.expected}
        actual = {
            offset: {name: getattr(item, name) for name in RangeKeyframe.model_fields}
            for offset, item in in_range.items()
        }
        if expected != actual:
            raise HTTPException(409, "Keyframes in this range have changed. Review the conflicts and try again.")
        if in_range and not payload.replace_existing:
            raise HTTPException(409, "Confirm replacement before changing saved keyframes in this range.")

        targets = {point.frame_offset: point for point in payload.keyframes}
        now = datetime.now(timezone.utc)
        for offset, item in in_range.items():
            point = targets.get(offset)
            if point is None:
                db.delete(item)
            elif point.id is not None and point.id != item.id:
                raise HTTPException(409, "The keyframe identity has changed. Review the range and try again.")
            elif point.model_dump(exclude={"id"}) != {k: actual[offset][k] for k in PlannedKeyframe.model_fields}:
                for name, value in point.model_dump(exclude={"id"}).items():
                    setattr(item, name, value)
                item.updated_at = now

        created = []
        for offset, point in targets.items():
            if offset not in in_range:
                item = VisualLayerKeyframe(
                    id=point.id or str(uuid4()),
                    visual_layer_id=layer_id,
                    created_at=now,
                    updated_at=now,
                    **point.model_dump(exclude={"id"}),
                )
                db.add(item)
                created.append(item)

        final_rows = [item for item in existing if item.frame_offset not in in_range or item.frame_offset in targets]
        result = [
            KeyframeOut.model_validate(item)
            for item in sorted(final_rows + created, key=lambda item: item.frame_offset)
        ]
        commit(db)
        return result
