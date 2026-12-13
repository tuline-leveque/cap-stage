from sqlalchemy.orm import Session

from ..entities.base import Base


class BaseRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def add(self, entity: Base) -> None:
        self.db.add(entity)

    def delete(self, entity: Base) -> None:
        self.db.delete(entity)

    def flush(self) -> None:
        self.db.flush()

    def commit(self) -> None:
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()
