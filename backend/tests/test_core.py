import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.db import Base, Offer
from app.ingestion import FakeDataAdapter, run_ingestion
from app.search import Criteria, LikeSearch


def raw(i: str, **extra: object) -> dict:
    return {"id": i, "urlOrigine": "https://example.org/" + i, "intitule": "Poste " + i,
            "entreprise": {"nom": "Acme"}, "dateCreation": "2026-01-01", **extra}


class Stub(FakeDataAdapter):
    def __init__(self, *items: dict) -> None:
        self.items = list(items)

    def fetch(self) -> list[dict]:
        return self.items


class Broken(FakeDataAdapter):
    def fetch(self) -> list[dict]:
        raise ConnectionError


@pytest.fixture
def db(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path}/t.db")
    Base.metadata.create_all(engine)
    with Session(engine, expire_on_commit=False) as session:
        yield session


def total(db: Session, **criteria: object) -> int:
    return LikeSearch(db).search(Criteria(**criteria))["total"]


def test_expired_duplicate_incomplete_rejected(db):
    run = run_ingestion(db, Stub(
        raw("a"), raw("b", intitule="Poste a"), raw("c", dateLimite="2000-01-01"),
        raw("d", entreprise=None), raw("e", urlOrigine=None)))
    assert run.nb_rejected == 1
    assert total(db) == 1
    assert total(db, include_incomplete=True) == 2


def test_radius_and_salary(db):
    far = {"latitude": 49.097, "longitude": 6.184}  # environ 45 km de Nancy
    run_ingestion(db, Stub(raw("a", lieuTravail=far)))
    assert total(db, lat=48.692, lon=6.184, radius_km=30) == 0
    assert total(db, salary_min=500) == 0
    assert total(db, salary_min=500, include_incomplete=True) == 1


def test_failed_import_expires_nothing(db):
    run_ingestion(db, Stub(raw("a")))
    assert run_ingestion(db, Broken()).status == "failed"
    assert db.scalars(select(Offer)).one().status == "active"
