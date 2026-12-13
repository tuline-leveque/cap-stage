import uuid
from datetime import datetime

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base, Decimal, Money, now


class IngestionRun(Base):
    __tablename__ = "ingestion_run"
    source: Mapped[str]
    started_at: Mapped[datetime] = mapped_column(default=now)
    finished_at: Mapped[datetime | None]
    status: Mapped[str] = mapped_column(default="running")
    nb_new: Mapped[int] = mapped_column(default=0)
    nb_updated: Mapped[int] = mapped_column(default=0)
    nb_expired: Mapped[int] = mapped_column(default=0)
    nb_rejected: Mapped[int] = mapped_column(default=0)
