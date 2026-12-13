import uuid
from typing import Any

from ..core.errors.exceptions import OfferNotFoundError, SortNotSupportedError
from ..entities.offer import Offer
from ..repositories.offer_repository import OfferRepository
from ..search.offer_search import Criteria, OfferSearch


class OfferService:
    def __init__(self, offers: OfferRepository, search: OfferSearch) -> None:
        self.offers, self.engine = offers, search

    def search(self, c: Criteria) -> dict[str, Any]:
        if c.sort not in ("date", "distance") or (c.sort == "distance" and not c.has_zone):
            raise SortNotSupportedError
        return self.engine.search(c)

    def reference(self, offer_id: uuid.UUID) -> Offer:
        """Retourne l'offre de référence si l'offre demandée est un doublon."""
        offer = self.offers.get(offer_id)
        if offer and offer.duplicate_of_id:
            offer = self.offers.get(offer.duplicate_of_id)
        if not offer:
            raise OfferNotFoundError
        return offer

    def detail(self, offer_id: uuid.UUID) -> Offer:
        offer = self.reference(offer_id)
        if offer.status == "expired":
            raise OfferNotFoundError
        return offer
