import uuid
from datetime import datetime

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base, Decimal, Money, now


class Offer(Base):
    __tablename__ = "offer"
    source: Mapped[str]
    source_id: Mapped[str]
    origin_url: Mapped[str]
    title: Mapped[str | None]
    company_name: Mapped[str | None]
    description: Mapped[str | None]
    search_text: Mapped[str]
    education_level: Mapped[str | None]
    city: Mapped[str | None]
    postal_code: Mapped[str | None]
    latitude: Mapped[float | None] = mapped_column(Decimal)
    longitude: Mapped[float | None] = mapped_column(Decimal)
    contract_type: Mapped[str | None]
    duration_months: Mapped[int | None]
    salary_monthly_min: Mapped[float | None] = mapped_column(Money)
    salary_monthly_max: Mapped[float | None] = mapped_column(Money)
    published_at: Mapped[datetime | None]
    expires_at: Mapped[datetime | None]
    status: Mapped[str] = mapped_column(default="active")
    imported_at: Mapped[datetime] = mapped_column(default=now)
    last_seen_at: Mapped[datetime]
    is_complete: Mapped[bool]
    duplicate_of_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("offer.id"))
