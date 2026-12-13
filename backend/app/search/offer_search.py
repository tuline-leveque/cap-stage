from dataclasses import dataclass
from typing import Any, Protocol


@dataclass(frozen=True)
class Criteria:
    q: str | None = None
    contract_type: str | None = None
    duration_min: int | None = None
    duration_max: int | None = None
    salary_min: float | None = None
    published_since_days: int | None = None
    lat: float | None = None
    lon: float | None = None
    radius_km: float | None = None
    include_incomplete: bool = False
    sort: str = "date"
    page: int = 1
    page_size: int = 20

    @property
    def has_zone(self) -> bool:
        return None not in (self.lat, self.lon, self.radius_km)


class OfferSearch(Protocol):
    def search(self, c: Criteria) -> dict[str, Any]: ...
