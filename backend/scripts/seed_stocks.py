from __future__ import annotations

import sys
from pathlib import Path

from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.db.session import get_session_factory
from app.models.stock import Stock
from app.services.market_data.universe import CURATED_UNIVERSE


def seed_stocks(db: Session) -> int:
    payload = [
        {
            "ticker": s.ticker,
            "company_name": s.company_name,
            "sector": s.sector,
            "industry": s.industry,
            "exchange": s.exchange,
            "currency": s.currency,
        }
        for s in CURATED_UNIVERSE
    ]
    stmt = pg_insert(Stock).values(payload)
    upsert = stmt.on_conflict_do_update(
        index_elements=["ticker"],
        set_={
            "company_name": stmt.excluded.company_name,
            "sector": stmt.excluded.sector,
            "industry": stmt.excluded.industry,
            "exchange": stmt.excluded.exchange,
            "currency": stmt.excluded.currency,
        },
    )
    db.execute(upsert)
    db.commit()
    return len(payload)


def main() -> None:
    session_factory = get_session_factory()
    with session_factory() as db:
        count = seed_stocks(db)
        print(f"Seeded/verified {count} stocks in the curated PortfolioLens universe.")


if __name__ == "__main__":
    main()
