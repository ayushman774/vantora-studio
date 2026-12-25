"""Validation contracts for Director planning and reviewed application."""

from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator


MAX_SHOT_FRAMES = 100000
MAX_DIRECTION_LENGTH = 5000


Identifier = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=128)]
Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=160)]
Description = Annotated[str, StringConstraints(max_length=10000)]
Direction = Annotated[str, StringConstraints(max_length=MAX_DIRECTION_LENGTH)]


class DirectorContract(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class DirectorScope(DirectorContract):
    project_id: Identifier
    season_id: Identifier
    episode_id: Identifier


class NewSceneDestination(DirectorContract):
    mode: Literal["new_scene"]


class AppendShotsDestination(DirectorContract):
    mode: Literal["append_shots"]
    scene_id: Identifier


DirectorDestination = Annotated[
    NewSceneDestination | AppendShotsDestination, Field(discriminator="mode")
]


class DirectorPlanRequest(DirectorContract):
    scope: DirectorScope
    destination: DirectorDestination
    brief: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=10000)]


class DirectorSceneDraft(DirectorContract):
    title: Title
    description: Description = ""
    location: str = Field(default="", max_length=160)
    time_of_day: str = Field(default="", max_length=80)


class DirectorShotDraft(DirectorContract):
    title: Title
    description: Description = ""
    framing: Direction = ""
    camera_movement: Direction = ""
    character_placement: Direction = ""
    action: Description = ""
    dialogue: Description = ""
    emotion: Direction = ""
    duration_frames: int = Field(ge=1, le=MAX_SHOT_FRAMES)


class DirectorPlanContent(DirectorContract):
    """Provider output and editable planning content, in playback order."""

    scene: DirectorSceneDraft | None = None
    shots: list[DirectorShotDraft] = Field(min_length=1, max_length=50)


class DirectorReviewedPlan(DirectorContract):
    scope: DirectorScope
    destination: DirectorDestination
    content: DirectorPlanContent
    destination_revision: Identifier

    @model_validator(mode="after")
    def match_content_to_destination(self) -> Self:
        needs_scene = self.destination.mode == "new_scene"
        if needs_scene != (self.content.scene is not None):
            raise ValueError("New-scene plans require a scene draft. Append plans must omit it.")
        return self


class DirectorProposal(DirectorReviewedPlan):
    source: Literal["deterministic", "model"]


class DirectorApplyRequest(DirectorReviewedPlan):
    approved: bool
    idempotency_key: Identifier

    @model_validator(mode="after")
    def require_approval(self) -> Self:
        if not self.approved:
            raise ValueError("Applying a Director plan requires explicit approval.")
        return self


class DirectorApplyResult(DirectorContract):
    scene_id: Identifier
    shot_ids: list[Identifier]
