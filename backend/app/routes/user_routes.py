from typing import Annotated, Any

from fastapi import APIRouter, Depends

from ..controllers.user_controller import UserController
from ..dependencies import CurrentUser, user_controller

router = APIRouter(prefix="/me")
Controller = Annotated[UserController, Depends(user_controller)]


@router.get("")
def get_me(controller: Controller, user: CurrentUser) -> dict[str, Any]:
    return controller.profile(user)


@router.delete("", status_code=204)
def delete_me(controller: Controller, user: CurrentUser) -> None:
    controller.delete(user)
