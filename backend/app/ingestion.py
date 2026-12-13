import json
import re
import threading
import unicodedata
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from .db import IngestionRun, Offer, now

_lock = threading.Lock()
DATA = Path(__file__).parents[2] / "data" / "fake_offers.json"


def normalize(text: str | None) -> str:
    plain = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode()
    return " ".join(re.sub(r"[^\w\s]", " ", plain.lower()).split())


def _date(value: str | None) -> datetime | None:
    return datetime.fromisoformat(value).replace(tzinfo=None) if value else None


class FakeDataAdapter:
    source = "fake"

    def fetch(self) -> list[dict[str, Any]]:
        return json.loads(DATA.read_text(encoding="utf-8"))["resultats"]

    def convert(self, raw: dict[str, Any]) -> dict[str, Any]:
        """Convertit une offre source ; lève ValueError si elle est inexploitable."""
        source_id, url = raw.get("id"), raw.get("urlOrigine") or ""
        if not source_id or not url.startswith(("http://", "https://")):
            raise ValueError("identifiant ou URL invalide")
        company = (raw.get("entreprise") or {}).get("nom")
        place = raw.get("lieuTravail") or {}
        pay = raw.get("salaire") or {}
        data = dict(
            source=self.source, source_id=source_id, origin_url=url,
            title=raw.get("intitule"), company_name=company,
            description=raw.get("description"), education_level=raw.get("niveau"),
            city=place.get("commune"), postal_code=place.get("codePostal"),
            latitude=place.get("latitude"), longitude=place.get("longitude"),
            contract_type=raw.get("typeContrat"), duration_months=raw.get("dureeMois"),
            salary_monthly_min=pay.get("min"), salary_monthly_max=pay.get("max"),
            published_at=_date(raw.get("dateCreation")),
            expires_at=_date(raw.get("dateLimite")),
        )
        data["search_text"] = normalize(
            f"{data['title'] or ''} {data['description'] or ''} {company or ''}"
        )
        data["is_complete"] = all((data["title"], company, data["published_at"]))
        return data


MERGEABLE = ("salary_monthly_min", "salary_monthly_max", "duration_months",
             "city", "postal_code", "latitude", "longitude")


def _rank(o: Offer) -> tuple[bool, int, bool, float]:
    filled = sum(v is not None for k, v in o.dict().items() if k != "duplicate_of_id")
    preferred = "la_bonne_alternance" if o.contract_type == "alternance" else "france_travail"
    return (o.status == "active", filled, o.source == preferred, -o.imported_at.timestamp())


def deduplicate(db: Session) -> None:
    groups: dict[tuple[str, str], list[Offer]] = defaultdict(list)
    for offer in db.scalars(select(Offer)):
        offer.duplicate_of_id = None
        if offer.title and offer.company_name:
            groups[normalize(offer.title), normalize(offer.company_name)].append(offer)
    for offers in groups.values():
        cities: dict[str, list[Offer]] = defaultdict(list)
        for offer in offers:
            cities[normalize(offer.city)].append(offer)
        no_city = cities.pop("", [])
        if cities:
            next(iter(cities.values())).extend(no_city)
        else:
            cities[""] = no_city
        for same in cities.values():
            ref, *others = sorted(same, key=_rank, reverse=True)
            for dup in others:
                dup.duplicate_of_id = ref.id
                for field in MERGEABLE:
                    if getattr(ref, field) is None:
                        setattr(ref, field, getattr(dup, field))


def run_ingestion(db: Session, adapter: Any = None) -> IngestionRun | None:
    """Retourne None si un import est déjà en cours."""
    adapter = adapter or FakeDataAdapter()
    if not _lock.acquire(blocking=False):
        return None
    try:
        run = IngestionRun(source=adapter.source, nb_new=0, nb_updated=0,
                           nb_expired=0, nb_rejected=0)
        db.add(run)
        db.commit()
        try:
            _import(db, adapter, run)
            run.status = "success"
        except Exception:
            db.rollback()
            run = db.merge(run)
            run.status = "failed"
            run.nb_new = run.nb_updated = run.nb_expired = run.nb_rejected = 0
        run.finished_at = now()
        db.commit()
        return run
    finally:
        _lock.release()


def _import(db: Session, adapter: Any, run: IngestionRun) -> None:
    stamp = now()
    known = {o.source_id: o for o in
             db.scalars(select(Offer).where(Offer.source == adapter.source))}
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
            db.add(offer)
            run.nb_new += 1
    for offer in known.values():
        outdated = offer.expires_at is not None and offer.expires_at < stamp
        status = "expired" if outdated or offer.last_seen_at != stamp else "active"
        if status == "expired" and offer.status != "expired":
            run.nb_expired += 1
        offer.status = status
    db.flush()
    deduplicate(db)
