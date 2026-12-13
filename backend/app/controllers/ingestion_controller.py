from typing import Any

from ..services.ingestion_service import IngestionService


class IngestionController:
    def __init__(self, service: IngestionService) -> None:
        self.service = service

    def run(self) -> dict[str, Any]:
        return self.service.run().dict()

    def history(self) -> list[dict[str, Any]]:
        return [r.dict() for r in self.service.history()]
