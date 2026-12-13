from sqlalchemy import select

from ..entities.user import User
from .base_repository import BaseRepository


class UserRepository(BaseRepository):
    def by_email(self, email: str) -> User | None:
        return self.db.scalar(select(User).where(User.email == email))
