import uuid
from typing import Any

from ..entities.user import User
from ..services.tracking_service import TrackingService


class TrackingController:
    def __init__(self, service: TrackingService) -> None:
        self.service = service

    def list_for(self, user: User, status: str | None) -> list[dict[str, Any]]:
        return [{**t.dict(), "offer": o.dict()} for t, o in self.service.list_for(user, status)]

    def save(self, user: User, offer_id: uuid.UUID, changes: dict) -> dict[str, Any]:
        return self.service.save(user, offer_id, changes).dict()

    def remove(self, user: User, offer_id: uuid.UUID) -> None:
        self.service.remove(user, offer_id)
