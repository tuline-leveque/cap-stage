import uuid
from datetime import timedelta
from math import cos, radians

from sqlalchemy import func, or_, select

from ..entities.base import now
from ..entities.offer import Offer
from ..search.offer_search import Criteria
from .base_repository import BaseRepository


class OfferRepository(BaseRepository):
    def get(self, offer_id: uuid.UUID) -> Offer | None:
        return self.db.get(Offer, offer_id)

    def all(self) -> list[Offer]:
        return list(self.db.scalars(select(Offer)))

    def by_source(self, source: str) -> list[Offer]:
        return list(self.db.scalars(select(Offer).where(Offer.source == source)))

    def find_matching(self, c: Criteria, text: str) -> list[Offer]:
        where = [Offer.status == "active", Offer.duplicate_of_id.is_(None),
                 or_(Offer.expires_at.is_(None), Offer.expires_at >= now())]
        if not c.include_incomplete:
            where.append(Offer.is_complete)
        if text:
            where.append(Offer.search_text.contains(text, autoescape=True))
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
        if c.has_zone:
            dlat = c.radius_km / 110
            dlon = dlat / max(cos(radians(c.lat)), 0.1)
            where += [Offer.latitude.between(c.lat - dlat, c.lat + dlat),
                      Offer.longitude.between(c.lon - dlon, c.lon + dlon)]
        query = select(Offer).where(*where).order_by(Offer.published_at.desc())
        return list(self.db.scalars(query))
