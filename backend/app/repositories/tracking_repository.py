import uuid

from sqlalchemy import select

from ..entities.offer_tracking import OfferTracking
from .base_repository import BaseRepository


class TrackingRepository(BaseRepository):
    def by_user(self, user_id: uuid.UUID, status: str | None = None) -> list[OfferTracking]:
        query = select(OfferTracking).where(OfferTracking.user_id == user_id)
        if status:
            query = query.where(OfferTracking.status == status)
        return list(self.db.scalars(query.order_by(OfferTracking.updated_at.desc())))
