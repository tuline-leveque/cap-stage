import uuid
from typing import Any

from ..search.offer_search import Criteria
from ..services.offer_service import OfferService


class OfferController:
    def __init__(self, service: OfferService) -> None:
        self.service = service

    def search(self, criteria: Criteria) -> dict[str, Any]:
        result = self.service.search(criteria)
        result["items"] = [{**o.dict(), "distance_km": d if d is None else round(d, 1)}
                           for o, d in result["items"]]
        return result

    def detail(self, offer_id: uuid.UUID) -> dict[str, Any]:
        return self.service.detail(offer_id).dict()
