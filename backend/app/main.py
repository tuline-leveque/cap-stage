from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from apscheduler.schedulers.background import BackgroundScheduler
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .core.errors.handlers import register_error_handlers
from .database import SessionLocal, init_db
from .dependencies import ingestion_service
from .routes import health_routes, ingestion_routes, offer_routes, tracking_routes, user_routes


def _scheduled_import() -> None:
    with SessionLocal() as db:
        ingestion_service(db).run()


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    init_db()
    _scheduled_import()
    scheduler = BackgroundScheduler()
    scheduler.add_job(_scheduled_import, "interval", hours=6)
    scheduler.start()
    yield
    scheduler.shutdown()


app = FastAPI(title="Cap Stage", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"],
                   allow_methods=["*"], allow_headers=["*"])
register_error_handlers(app)
for module in (health_routes, offer_routes, tracking_routes, user_routes, ingestion_routes):
    app.include_router(module.router, prefix="/api/v1")
