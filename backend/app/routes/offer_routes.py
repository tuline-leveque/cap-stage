import uuid
from typing import Annotated, Any, Literal

from fastapi import APIRouter, Depends, Query

from ..controllers.offer_controller import OfferController
from ..dependencies import offer_controller
from ..search.offer_search import Criteria

router = APIRouter(prefix="/offers")
Controller = Annotated[OfferController, Depends(offer_controller)]


@router.get("")
def list_offers(
    controller: Controller,
    q: str | None = None,
    contract_type: Literal["stage", "alternance", "autre"] | None = None,
    duration_min: Annotated[int | None, Query(ge=0)] = None,
    duration_max: Annotated[int | None, Query(ge=0)] = None,
    salary_min: Annotated[float | None, Query(ge=0)] = None,
    published_since_days: Annotated[int | None, Query(ge=1, le=365)] = None,
    lat: Annotated[float | None, Query(ge=-90, le=90)] = None,
    lon: Annotated[float | None, Query(ge=-180, le=180)] = None,
    radius_km: Annotated[float | None, Query(gt=0, le=200)] = None,
    sort: str = "date",
    include_incomplete: bool = False,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> dict[str, Any]:
    return controller.search(Criteria(
        q, contract_type, duration_min, duration_max, salary_min, published_since_days,
        lat, lon, radius_km, include_incomplete, sort, page, page_size))


@router.get("/{offer_id}")
def offer_detail(offer_id: uuid.UUID, controller: Controller) -> dict[str, Any]:
    return controller.detail(offer_id)
