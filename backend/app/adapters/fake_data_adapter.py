import json
from datetime import datetime
from typing import Any

from ..database import DATA_DIR
from ..text import normalize

DATA = DATA_DIR / "fake_offers.json"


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
