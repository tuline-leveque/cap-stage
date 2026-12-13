import os
import uuid
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import ForeignKey, Text, UniqueConstraint, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

URL = os.getenv("DATABASE_URL", "sqlite:///./capstage.db")
engine = create_engine(URL)
Session = sessionmaker(engine, expire_on_commit=False)

if URL.startswith("sqlite"):
    @event.listens_for(engine, "connect")
    def _pragmas(conn: Any, _: Any) -> None:
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")


def now() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


class Base(DeclarativeBase):
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)

    def dict(self) -> dict[str, Any]:
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class User(Base):
    __tablename__ = "user"
    email: Mapped[str] = mapped_column(unique=True)
    name: Mapped[str]
    password_hash: Mapped[str | None]
    cv_path: Mapped[str | None]
    created_at: Mapped[datetime] = mapped_column(default=now)


class Offer(Base):
    __tablename__ = "offer"
    __table_args__ = (UniqueConstraint("source", "source_id"),)
    source: Mapped[str]
    source_id: Mapped[str]
    origin_url: Mapped[str] = mapped_column(Text)
    title: Mapped[str | None]
    company_name: Mapped[str | None]
    description: Mapped[str | None] = mapped_column(Text)
    search_text: Mapped[str] = mapped_column(Text)
    education_level: Mapped[str | None]
    city: Mapped[str | None]
    postal_code: Mapped[str | None]
    latitude: Mapped[float | None]
    longitude: Mapped[float | None]
    contract_type: Mapped[str | None]
    duration_months: Mapped[int | None]
    salary_monthly_min: Mapped[float | None]
    salary_monthly_max: Mapped[float | None]
    published_at: Mapped[datetime | None]
    expires_at: Mapped[datetime | None]
    status: Mapped[str] = mapped_column(default="active")
    imported_at: Mapped[datetime] = mapped_column(default=now)
    last_seen_at: Mapped[datetime]
    is_complete: Mapped[bool]
    duplicate_of_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("offer.id"))


class Tracking(Base):
    __tablename__ = "offer_tracking"
    __table_args__ = (UniqueConstraint("user_id", "offer_id"),)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("user.id", ondelete="CASCADE"))
    offer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("offer.id"))
    status: Mapped[str]
    notes: Mapped[str | None] = mapped_column(Text)
    updated_at: Mapped[datetime] = mapped_column(default=now, onupdate=now)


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
