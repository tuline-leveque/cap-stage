import os
from collections.abc import Iterator
from pathlib import Path
from typing import Any

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import Session, sessionmaker

DATA_DIR = Path(__file__).parents[2] / "data"
URL = os.getenv("DATABASE_URL", "sqlite:///./capstage.db")


def make_engine(url: str) -> Engine:
    engine = create_engine(url)
    if url.startswith("sqlite"):
        @event.listens_for(engine, "connect")
        def _pragmas(conn: Any, _: Any) -> None:
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA foreign_keys=ON")
    return engine


engine = make_engine(URL)
SessionLocal = sessionmaker(engine, expire_on_commit=False)


def get_db() -> Iterator[Session]:
    with SessionLocal() as db:
        yield db


def run_sql(target: Engine, filename: str) -> None:
    script = (DATA_DIR / filename).read_text(encoding="utf-8")
    with target.begin() as conn:
        for statement in script.split(";\n"):
            if statement.strip():
                conn.exec_driver_sql(statement)


def init_db(target: Engine = engine) -> None:
    """Crée les tables, puis insère les fausses données si la base est vide."""
    run_sql(target, "schema.sql")
    with target.connect() as conn:
        empty = not conn.exec_driver_sql(
            'SELECT (SELECT COUNT(*) FROM offer) + (SELECT COUNT(*) FROM "user")').scalar()
    if empty:
        run_sql(target, "seed.sql")
