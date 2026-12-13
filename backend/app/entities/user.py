import uuid
from datetime import datetime

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base, Decimal, Money, now


class User(Base):
    __tablename__ = "user"
    email: Mapped[str]
    name: Mapped[str]
    password_hash: Mapped[str | None]
    cv_path: Mapped[str | None]
    created_at: Mapped[datetime] = mapped_column(default=now)
