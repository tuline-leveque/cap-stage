import logging
import os
import uuid
from collections.abc import Iterator
from contextlib import asynccontextmanager
from typing import Annotated, Any, Literal

from apscheduler.schedulers.background import BackgroundScheduler
from fastapi import APIRouter, Depends, FastAPI, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, OperationalError
from sqlalchemy.orm import Session as Db
from starlette.exceptions import HTTPException

from .db import Base, IngestionRun, Offer, Session, Tracking, User, engine
from .ingestion import run_ingestion
from .search import Criteria, LikeSearch, OfferSearch

LEA = "lea@example.org"
Status = Literal["saved", "applied", "interview_scheduled", "accepted", "rejected"]


class AppError(Exception):
    def __init__(self, code: str, status: int = 400) -> None:
        self.code, self.status = code, status


def get_db() -> Iterator[Db]:
    with Session() as db:
        yield db


DbDep = Annotated[Db, Depends(get_db)]


def get_current_user(db: DbDep) -> User:
    user = db.scalar(select(User).where(User.email == LEA))
    if not user:
        raise AppError("UNAUTHORIZED", 401)
    return user


def get_search(db: DbDep) -> OfferSearch:
    return LikeSearch(db)


Me = Annotated[User, Depends(get_current_user)]
api = APIRouter(prefix="/api/v1")


@api.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@api.get("/offers")
def offers(
    search: Annotated[OfferSearch, Depends(get_search)],
    q: str | None = None,
    contract_type: Literal["stage", "alternance", "autre"] | None = None,
    duration_min: Annotated[int | None, Query(ge=0)] = None,
    duration_max: Annotated[int | None, Query(ge=0)] = None,
    salary_min: Annotated[float | None, Query(ge=0)] = None,
    published_since_days: Annotated[int | None, Query(ge=1, le=365)] = None,
    lat: Annotated[float | None, Query(ge=-90, le=90)] = None,
    lon: Annotated[float | None, Query(ge=-180, le=180)] = None,
    radius_km: Annotated[float | None, Query(gt=0, le=200)] = None,
    sort: str = "date",
    include_incomplete: bool = False,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> dict[str, Any]:
    zone = None not in (lat, lon, radius_km)
    if sort not in ("date", "distance") or (sort == "distance" and not zone):
        raise AppError("SORT_NOT_SUPPORTED", 422)
    return search.search(Criteria(
        q, contract_type, duration_min, duration_max, salary_min, published_since_days,
        lat if zone else None, lon if zone else None, radius_km if zone else None,
        include_incomplete, sort, page, page_size))


def _offer(db: Db, offer_id: uuid.UUID) -> Offer:
    offer = db.get(Offer, offer_id)
    if not offer:
        raise AppError("OFFER_NOT_FOUND", 404)
    return db.get(Offer, offer.duplicate_of_id) if offer.duplicate_of_id else offer


@api.get("/offers/{offer_id}")
def offer_detail(offer_id: uuid.UUID, db: DbDep) -> dict[str, Any]:
    offer = _offer(db, offer_id)
    if offer.status == "expired":
        raise AppError("OFFER_NOT_FOUND", 404)
    return offer.dict()


class TrackingIn(BaseModel):
    status: Status
    notes: str | None = None


@api.get("/me/trackings")
def trackings(db: DbDep, me: Me, status: Status | None = None) -> list[dict[str, Any]]:
    query = select(Tracking).where(Tracking.user_id == me.id)
    if status:
        query = query.where(Tracking.status == status)
    return [{**t.dict(), "offer": _offer(db, t.offer_id).dict()}
            for t in db.scalars(query.order_by(Tracking.updated_at.desc()))]


def _find(db: Db, me: User, offer_id: uuid.UUID) -> Tracking | None:
    """Retrouve le suivi, même posé sur un doublon de la même offre."""
    ref = _offer(db, offer_id).id
    mine = db.scalars(select(Tracking).where(Tracking.user_id == me.id))
    return next((t for t in mine if _offer(db, t.offer_id).id == ref), None)


@api.put("/me/trackings/{offer_id}")
def put_tracking(offer_id: uuid.UUID, body: TrackingIn, db: DbDep, me: Me) -> dict[str, Any]:
    tracking = _find(db, me, offer_id)
    if not tracking:
        tracking = Tracking(user_id=me.id, offer_id=offer_id)
        db.add(tracking)
    tracking.status = body.status
    if "notes" in body.model_fields_set:
        tracking.notes = body.notes
    db.commit()
    return tracking.dict()


@api.delete("/me/trackings/{offer_id}", status_code=204)
def delete_tracking(offer_id: uuid.UUID, db: DbDep, me: Me) -> None:
    tracking = _find(db, me, offer_id)
    if tracking:
        db.delete(tracking)
        db.commit()


@api.get("/me")
def get_me(me: Me) -> dict[str, Any]:
    return {"id": me.id, "email": me.email, "name": me.name}


@api.delete("/me", status_code=204)
def delete_me(db: DbDep, me: Me) -> None:
    db.delete(me)
    db.commit()


def dev_only() -> None:
    if os.getenv("APP_ENV", "development") != "development":
        raise AppError("FORBIDDEN", 403)


admin = APIRouter(prefix="/admin/ingestion", dependencies=[Depends(dev_only)])


@admin.post("/run")
def ingest(db: DbDep) -> dict[str, Any]:
    run = run_ingestion(db)
    if not run:
        raise AppError("INGESTION_ALREADY_RUNNING", 409)
    return run.dict()


@admin.get("/runs")
def runs(db: DbDep) -> list[dict[str, Any]]:
    query = select(IngestionRun).order_by(IngestionRun.started_at.desc())
    return [r.dict() for r in db.scalars(query)]


def _scheduled() -> None:
    with Session() as db:
        run_ingestion(db)


@asynccontextmanager
async def lifespan(_: FastAPI):  # type: ignore[no-untyped-def]
    Base.metadata.create_all(engine)
    with Session() as db:
        if not db.scalar(select(User).where(User.email == LEA)):
            db.add(User(email=LEA, name="Léa"))
            db.commit()
    _scheduled()
    scheduler = BackgroundScheduler()
    scheduler.add_job(_scheduled, "interval", hours=6)
    scheduler.start()
    yield
    scheduler.shutdown()


def error(code: str, status: int, details: list[dict[str, str]] | None = None) -> JSONResponse:
    return JSONResponse({"error": {"code": code, "params": {}, "details": details or [],
                                   "request_id": uuid.uuid4().hex[:8]}}, status)


api.include_router(admin)
app = FastAPI(title="Cap Stage", lifespan=lifespan)
app.include_router(api)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"],
                   allow_methods=["*"], allow_headers=["*"])


@app.exception_handler(AppError)
def on_app_error(_: Request, e: AppError) -> JSONResponse:
    return error(e.code, e.status)


@app.exception_handler(RequestValidationError)
def on_validation(_: Request, e: RequestValidationError) -> JSONResponse:
    codes = {"less_than_equal": "VALUE_TOO_LARGE", "greater_than_equal": "VALUE_TOO_SMALL",
             "greater_than": "VALUE_TOO_SMALL"}
    return error("VALIDATION_ERROR", 422, [
        {"field": str(x["loc"][-1]), "code": codes.get(x["type"], "INVALID_VALUE")}
        for x in e.errors()])


@app.exception_handler(HTTPException)
def on_http(_: Request, e: HTTPException) -> JSONResponse:
    return error("HTTP_ERROR", e.status_code)


@app.exception_handler(IntegrityError)
def on_conflict(_: Request, e: IntegrityError) -> JSONResponse:
    return error("CONFLICT", 409)


@app.exception_handler(OperationalError)
def on_database(_: Request, e: OperationalError) -> JSONResponse:
    return error("DATABASE_UNAVAILABLE", 503)


@app.exception_handler(Exception)
def on_unexpected(_: Request, e: Exception) -> JSONResponse:
    logging.exception("Erreur imprévue")
    return error("INTERNAL_ERROR", 500)
