from collections import defaultdict

from ..entities.offer import Offer
from ..text import normalize

MERGEABLE = ("salary_monthly_min", "salary_monthly_max", "duration_months",
             "city", "postal_code", "latitude", "longitude")


def _rank(o: Offer) -> tuple[bool, int, bool, float]:
    filled = sum(v is not None for k, v in o.dict().items() if k != "duplicate_of_id")
    preferred = "la_bonne_alternance" if o.contract_type == "alternance" else "france_travail"
    return (o.status == "active", filled, o.source == preferred, -o.imported_at.timestamp())


def deduplicate(offers_list: list[Offer]) -> None:
    groups: dict[tuple[str, str], list[Offer]] = defaultdict(list)
    for offer in offers_list:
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
