import threading
from typing import Any

from ..adapters.fake_data_adapter import FakeDataAdapter
from ..core.errors.exceptions import IngestionRunningError
from ..entities.base import now
from ..entities.ingestion_run import IngestionRun
from ..entities.offer import Offer
from ..repositories.ingestion_repository import IngestionRepository
from ..repositories.offer_repository import OfferRepository
from .deduplication import deduplicate

_lock = threading.Lock()


class IngestionService:
    def __init__(self, runs: IngestionRepository, offers: OfferRepository) -> None:
        self.runs, self.offers = runs, offers

    def history(self) -> list[IngestionRun]:
        return self.runs.history()

    def run(self, adapter: Any = None) -> IngestionRun:
        adapter = adapter or FakeDataAdapter()
        if not _lock.acquire(blocking=False):
            raise IngestionRunningError
        try:
            run = IngestionRun(source=adapter.source, nb_new=0, nb_updated=0,
                               nb_expired=0, nb_rejected=0)
            self.runs.add(run)
            self.runs.commit()
            try:
                self._import(adapter, run)
                run.status = "success"
            except Exception:
                self.runs.rollback()
                run = self.runs.reload(run)
                run.status = "failed"
                run.nb_new = run.nb_updated = run.nb_expired = run.nb_rejected = 0
            run.finished_at = now()
            self.runs.commit()
            return run
        finally:
            _lock.release()

    def _import(self, adapter: Any, run: IngestionRun) -> None:
        stamp = now()
        known = {o.source_id: o for o in self.offers.by_source(adapter.source)}
        for raw in adapter.fetch():
            try:
                data = adapter.convert(raw)
            except (ValueError, TypeError, AttributeError):
                run.nb_rejected += 1
                continue
            offer = known.get(data["source_id"])
            if offer:
                for key, value in data.items():
                    setattr(offer, key, value)
                offer.last_seen_at = stamp
                run.nb_updated += 1
            else:
                offer = Offer(**data, last_seen_at=stamp, imported_at=stamp, status="active")
                known[offer.source_id] = offer
                self.offers.add(offer)
                run.nb_new += 1
        for offer in known.values():
            outdated = offer.expires_at is not None and offer.expires_at < stamp
            status = "expired" if outdated or offer.last_seen_at != stamp else "active"
            if status == "expired" and offer.status != "expired":
                run.nb_expired += 1
            offer.status = status
        self.offers.flush()
        deduplicate(self.offers.all())
