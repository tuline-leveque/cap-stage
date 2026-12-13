from sqlalchemy import select

from ..entities.ingestion_run import IngestionRun
from .base_repository import BaseRepository


class IngestionRepository(BaseRepository):
    def history(self) -> list[IngestionRun]:
        return list(self.db.scalars(
            select(IngestionRun).order_by(IngestionRun.started_at.desc())))

    def reload(self, run: IngestionRun) -> IngestionRun:
        return self.db.merge(run)
