import uuid
from datetime import datetime

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base, Decimal, Money, now


class OfferTracking(Base):
    __tablename__ = "offer_tracking"
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("user.id"))
    offer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("offer.id"))
    status: Mapped[str]
    notes: Mapped[str | None]
    updated_at: Mapped[datetime] = mapped_column(default=now, onupdate=now)
