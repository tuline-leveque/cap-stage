import uuid

from ..entities.offer import Offer
from ..entities.offer_tracking import OfferTracking
from ..entities.user import User
from ..repositories.tracking_repository import TrackingRepository
from .offer_service import OfferService


class TrackingService:
    def __init__(self, trackings: TrackingRepository, offers: OfferService) -> None:
        self.trackings, self.offers = trackings, offers

    def list_for(self, user: User, status: str | None) -> list[tuple[OfferTracking, Offer]]:
        return [(t, self.offers.reference(t.offer_id))
                for t in self.trackings.by_user(user.id, status)]

    def _find(self, user: User, offer_id: uuid.UUID) -> OfferTracking | None:
        ref = self.offers.reference(offer_id).id
        return next((t for t in self.trackings.by_user(user.id)
                     if self.offers.reference(t.offer_id).id == ref), None)

    def save(self, user: User, offer_id: uuid.UUID, changes: dict) -> OfferTracking:
        tracking = self._find(user, offer_id)
        if not tracking:
            tracking = OfferTracking(user_id=user.id, offer_id=offer_id)
            self.trackings.add(tracking)
        for key, value in changes.items():
            setattr(tracking, key, value)
        self.trackings.commit()
        return tracking

    def remove(self, user: User, offer_id: uuid.UUID) -> None:
        tracking = self._find(user, offer_id)
        if tracking:
            self.trackings.delete(tracking)
            self.trackings.commit()
