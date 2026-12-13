from dataclasses import dataclass, replace
from datetime import timedelta
from math import asin, cos, radians, sin, sqrt
from typing import Any, Protocol

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from .db import Offer, now
from .ingestion import normalize

FEW_RESULTS, WIDEN_KM, MAX_KM = 10, 10, 200


@dataclass(frozen=True)
class Criteria:
    q: str | None = None
    contract_type: str | None = None
    duration_min: int | None = None
    duration_max: int | None = None
    salary_min: float | None = None
    published_since_days: int | None = None
    lat: float | None = None
    lon: float | None = None
    radius_km: float | None = None
    include_incomplete: bool = False
    sort: str = "date"
    page: int = 1
    page_size: int = 20


class OfferSearch(Protocol):
    def search(self, c: Criteria) -> dict[str, Any]: ...


def distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    a = (sin(radians(lat2 - lat1) / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2))
         * sin(radians(lon2 - lon1) / 2) ** 2)
    return 12742 * asin(sqrt(a))


class LikeSearch:
    def __init__(self, db: Session) -> None:
        self.db = db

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
        items = [{**o.dict(), "distance_km": d if d is None else round(d, 1)}
                 for o, d in found[start:start + c.page_size]]
        return {"items": items, "total": len(found), "page": c.page,
                "page_size": c.page_size, "widening_suggestion": widening}

    def _match(self, c: Criteria) -> list[tuple[Offer, float | None]]:
        where = [Offer.status == "active", Offer.duplicate_of_id.is_(None),
                 or_(Offer.expires_at.is_(None), Offer.expires_at >= now())]
        if not c.include_incomplete:
            where.append(Offer.is_complete)
        if c.q and normalize(c.q):
            where.append(Offer.search_text.contains(normalize(c.q), autoescape=True))
        if c.contract_type:
            where.append(Offer.contract_type == c.contract_type)
        if c.duration_min is not None:
            where.append(Offer.duration_months >= c.duration_min)
        if c.duration_max is not None:
            where.append(Offer.duration_months <= c.duration_max)
        if c.salary_min is not None:
            pay = func.coalesce(Offer.salary_monthly_min, Offer.salary_monthly_max)
            ok = pay >= c.salary_min
            where.append(or_(ok, pay.is_(None)) if c.include_incomplete else ok)
        if c.published_since_days is not None:
            where.append(Offer.published_at >= now() - timedelta(c.published_since_days))
        zone = c.lat is not None and c.lon is not None and c.radius_km is not None
        if zone:
            dlat = c.radius_km / 110
            dlon = dlat / max(cos(radians(c.lat)), 0.1)
            where += [Offer.latitude.between(c.lat - dlat, c.lat + dlat),
                      Offer.longitude.between(c.lon - dlon, c.lon + dlon)]
        query = select(Offer).where(*where).order_by(Offer.published_at.desc())
        result: list[tuple[Offer, float | None]] = []
        for o in self.db.scalars(query):
            d = distance_km(c.lat, c.lon, o.latitude, o.longitude) if zone else None
            if d is None or d <= c.radius_km:
                result.append((o, d))
        return result
