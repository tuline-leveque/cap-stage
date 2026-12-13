from dataclasses import replace
from math import asin, cos, radians, sin, sqrt
from typing import Any

from ..entities.offer import Offer
from ..repositories.offer_repository import OfferRepository
from ..text import normalize
from .offer_search import Criteria

FEW_RESULTS, WIDEN_KM, MAX_KM = 10, 10, 200


def distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    a = (sin(radians(lat2 - lat1) / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2))
         * sin(radians(lon2 - lon1) / 2) ** 2)
    return 12742 * asin(sqrt(a))


class LikeSearch:
    def __init__(self, offers: OfferRepository) -> None:
        self.offers = offers

    def search(self, c: Criteria) -> dict[str, Any]:
        found = self._match(c)
        if c.sort == "distance":
            found.sort(key=lambda x: x[1] or 0)
        start = (c.page - 1) * c.page_size
        widening = None
        if c.radius_km is not None and len(found) < FEW_RESULTS and c.radius_km < MAX_KM:
            radius = min(c.radius_km + WIDEN_KM, MAX_KM)
            total = len(self._match(replace(c, radius_km=radius)))
            if total > len(found):
                widening = {"radius_km": radius, "total": total}
        items = [(o, d) for o, d in found[start:start + c.page_size]]
        return {"items": items, "total": len(found), "page": c.page,
                "page_size": c.page_size, "widening_suggestion": widening}

    def _match(self, c: Criteria) -> list[tuple[Offer, float | None]]:
        result: list[tuple[Offer, float | None]] = []
        for o in self.offers.find_matching(c, normalize(c.q)):
            d = distance_km(c.lat, c.lon, o.latitude, o.longitude) if c.has_zone else None
            if d is None or d <= c.radius_km:
                result.append((o, d))
        return result
