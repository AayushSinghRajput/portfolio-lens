from __future__ import annotations

import argparse
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.db.session import get_session_factory
from app.services.market_data.collector import collect_market_data


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Collect historical daily market data from Yahoo Finance into Neon PostgreSQL."
    )
    parser.add_argument(
        "--period",
        default="1y",
        help="Yahoo Finance lookback period (default: 1y).",
    )
    parser.add_argument(
        "--tickers",
        nargs="*",
        default=None,
        help="Optional subset of tickers to refresh.",
    )
    args = parser.parse_args()

    session_factory = get_session_factory()
    with session_factory() as db:
        results = collect_market_data(db, tickers=args.tickers, period=args.period)

    succeeded = sum(1 for r in results if r.status == "SUCCESS")
    failed = sum(1 for r in results if r.status != "SUCCESS")
    for r in results:
        detail = f"{r.records_collected} rows" if r.status == "SUCCESS" else f"ERROR: {r.error_message}"
        print(f"[{r.status}] {r.ticker}: {detail}")
    print(f"Collection complete: {succeeded} succeeded, {failed} failed.")
    if succeeded == 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
