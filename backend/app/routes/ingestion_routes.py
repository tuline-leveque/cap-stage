import os
from typing import Annotated, Any

from fastapi import APIRouter, Depends

from ..controllers.ingestion_controller import IngestionController
from ..core.errors.exceptions import ForbiddenError
from ..dependencies import ingestion_controller


def dev_only() -> None:
    if os.getenv("APP_ENV", "development") != "development":
        raise ForbiddenError


router = APIRouter(prefix="/admin/ingestion", dependencies=[Depends(dev_only)])
Controller = Annotated[IngestionController, Depends(ingestion_controller)]


@router.post("/run")
def run_import(controller: Controller) -> dict[str, Any]:
    return controller.run()


@router.get("/runs")
def list_runs(controller: Controller) -> list[dict[str, Any]]:
    return controller.history()
