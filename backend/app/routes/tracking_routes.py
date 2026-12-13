import uuid
from typing import Annotated, Any, Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from ..controllers.tracking_controller import TrackingController
from ..dependencies import CurrentUser, tracking_controller

router = APIRouter(prefix="/me/trackings")
Controller = Annotated[TrackingController, Depends(tracking_controller)]
Status = Literal["saved", "applied", "interview_scheduled", "accepted", "rejected"]


class TrackingIn(BaseModel):
    status: Status
    notes: str | None = None


@router.get("")
def list_trackings(controller: Controller, user: CurrentUser,
                   status: Status | None = None) -> list[dict[str, Any]]:
    return controller.list_for(user, status)


@router.put("/{offer_id}")
def put_tracking(offer_id: uuid.UUID, body: TrackingIn, controller: Controller,
                 user: CurrentUser) -> dict[str, Any]:
    return controller.save(user, offer_id, body.model_dump(exclude_unset=True))


@router.delete("/{offer_id}", status_code=204)
def delete_tracking(offer_id: uuid.UUID, controller: Controller, user: CurrentUser) -> None:
    controller.remove(user, offer_id)
