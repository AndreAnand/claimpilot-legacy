"""Create the SinistraNet schema, load synthetic data and (on Postgres) build the warehouse.

Usage:
    python -m legacy_claims.seed            # create + load if empty
    python -m legacy_claims.seed --reset    # drop and reload everything
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path

from sqlalchemy import insert, text

from .db import count_rows, garages, get_engine, metadata, polices, sinistres
from .generator import generate

SQL_DIR = Path(os.getenv("LEGACY_SQL_DIR", Path(__file__).resolve().parents[2] / "sql"))


def seed(reset: bool = False, n_policies: int = 2000, n_claims: int = 3000) -> dict:
    engine = get_engine()
    is_pg = engine.dialect.name == "postgresql"
    if reset:
        with engine.begin() as c:
            if is_pg:
                c.execute(text("DROP SCHEMA IF EXISTS marts CASCADE"))
        metadata.drop_all(engine)
    metadata.create_all(engine)

    loaded = False
    if count_rows(engine) == 0:
        ds = generate(n_policies=n_policies, n_claims=n_claims)
        with engine.begin() as c:
            c.execute(insert(garages), ds.garages)
            c.execute(insert(polices), ds.policies)
            c.execute(insert(sinistres), ds.claims)
        loaded = True

    if is_pg:
        build_warehouse(engine)
    return {"dialect": engine.dialect.name, "loaded": loaded, "claims": count_rows(engine)}


def build_warehouse(engine) -> None:
    sql = (SQL_DIR / "warehouse.sql").read_text()
    ro_user = os.getenv("WAREHOUSE_RO_USER", "copilot_readonly")
    ro_pass = os.getenv("WAREHOUSE_RO_PASSWORD", "change-me-readonly")
    with engine.begin() as c:
        c.exec_driver_sql(sql)
        # Least privilege: the copilot role can read the marts schema and nothing else.
        exists = c.execute(text("SELECT 1 FROM pg_roles WHERE rolname = :u"), {"u": ro_user}).first()
        verb = "ALTER" if exists else "CREATE"
        c.exec_driver_sql(f"{verb} ROLE {ro_user} LOGIN PASSWORD '{ro_pass.replace(chr(39), '')}'")
        c.exec_driver_sql(f"REVOKE ALL ON SCHEMA public FROM {ro_user}")
        c.exec_driver_sql(f"GRANT USAGE ON SCHEMA marts TO {ro_user}")
        c.exec_driver_sql(f"GRANT SELECT ON ALL TABLES IN SCHEMA marts TO {ro_user}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--reset", action="store_true")
    args = ap.parse_args()
    print(seed(reset=args.reset))


if __name__ == "__main__":
    main()
