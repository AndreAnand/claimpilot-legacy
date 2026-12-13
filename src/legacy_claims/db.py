"""Database access for SinistraNet (the simulated legacy claims system).

Works with Postgres (Docker Compose) or SQLite (tests, quick local runs).
Table and column names are French on purpose: this is the customer's legacy schema.
"""
from __future__ import annotations

import os

from sqlalchemy import Boolean, Column, Date, Float, Integer, MetaData, String, Table, Text, create_engine
from sqlalchemy.engine import Engine

metadata = MetaData()

garages = Table(
    "garages", metadata,
    Column("garage_id", String(10), primary_key=True),
    Column("nom", String(120), nullable=False),
    Column("ville", String(60), nullable=False),
    Column("taux_horaire_eur", Integer, nullable=False),
    Column("agree", Boolean, nullable=False),
    Column("capacite_semaine", Integer, nullable=False),
)

polices = Table(
    "polices", metadata,
    Column("num_police", String(20), primary_key=True),
    Column("titulaire", String(120), nullable=False),
    Column("date_effet", Date, nullable=False),
    Column("formule", String(20), nullable=False),
    Column("franchise_eur", Integer, nullable=False),
    Column("options", String(200), nullable=False, default=""),
    Column("vehicule", String(80), nullable=False),
    Column("bonus_malus", Float, nullable=False),
    Column("statut", String(12), nullable=False),
)

sinistres = Table(
    "sinistres", metadata,
    Column("num_sinistre", String(14), primary_key=True),
    Column("num_police", String(20), nullable=False, index=True),
    Column("date_survenance", Date, nullable=False),
    Column("date_declaration", Date, nullable=False),
    Column("type_sinistre", String(30), nullable=False),
    Column("circonstances", Text, nullable=False),
    Column("montant_estime_eur", Float, nullable=False),
    Column("montant_regle_eur", Float),
    Column("statut", String(20), nullable=False),
    Column("garage_id", String(10)),
    Column("iban_tiers", String(40)),
    Column("pieces", String(200), nullable=False, default=""),
)

_engine: Engine | None = None


def database_url() -> str:
    return os.getenv("DATABASE_URL", "sqlite:///./sinistranet.db")


def get_engine() -> Engine:
    global _engine
    if _engine is None:
        _engine = create_engine(database_url(), pool_pre_ping=True, future=True)
    return _engine


def reset_engine(url: str | None = None) -> Engine:
    """Used by tests to point the app at a fresh database."""
    global _engine
    if url:
        os.environ["DATABASE_URL"] = url
    _engine = None
    return get_engine()


def count_rows(engine: Engine) -> int:
    from sqlalchemy import func, inspect, select
    if not inspect(engine).has_table("sinistres"):
        return 0
    with engine.connect() as c:
        return c.execute(select(func.count()).select_from(sinistres)).scalar_one()
