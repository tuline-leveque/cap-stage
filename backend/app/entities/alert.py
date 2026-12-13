import uuid
from datetime import datetime

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base, Decimal, Money, now


class Alert(Base):
    __tablename__ = "alert"
    user_id: Mapped[uuid.UUID]
    name: Mapped[str]
    is_active: Mapped[bool]
    frequency: Mapped[str]
    channel: Mapped[str]
    last_run_at: Mapped[datetime | None]


class Criterion(Base):
    __tablename__ = "criterion"
    alert_id: Mapped[uuid.UUID]
    keyword: Mapped[str | None]
    contract_type: Mapped[str | None]
    duration_min_months: Mapped[int | None]
    duration_max_months: Mapped[int | None]
    center_lat: Mapped[float | None] = mapped_column(Decimal)
    center_lon: Mapped[float | None] = mapped_column(Decimal)
    radius_km: Mapped[float | None] = mapped_column(Money)
    salary_min: Mapped[float | None] = mapped_column(Money)


class Notification(Base):
    __tablename__ = "notification"
    user_id: Mapped[uuid.UUID]
    alert_id: Mapped[uuid.UUID]
    offer_id: Mapped[uuid.UUID]
    created_at: Mapped[datetime] = mapped_column(default=now)
    read_at: Mapped[datetime | None]
