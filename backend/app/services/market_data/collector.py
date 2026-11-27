from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Any, Callable

import pandas as pd
import yfinance as yf
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

from app.models.historical_price import HistoricalPrice
from app.models.ingestion_log import DataIngestionLog
from app.models.stock import Stock

logger = logging.getLogger(__name__)

PRICE_QUANT = Decimal("0.0001")


@dataclass(frozen=True)
class TickerCollectionResult:
    ticker: str
    status: str
    records_collected: int
    error_message: str | None = None


def _to_decimal(value: Any) -> Decimal | None:
    if value is None or pd.isna(value):
        return None
    try:
        dec = Decimal(str(float(value))).quantize(PRICE_QUANT, rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError, TypeError):
        return None
    if not dec.is_finite() or dec <= Decimal("0"):
        return None
    return dec


def _to_int(value: Any) -> int | None:
    if value is None or pd.isna(value):
        return None
    try:
        parsed = int(float(value))
    except (ValueError, TypeError):
        return None
    return parsed if parsed >= 0 else None


def normalize_yfinance_frame(raw_df: pd.DataFrame, ticker: str) -> list[dict[str, Any]]:
    """Validate and normalize a Yahoo Finance OHLCV DataFrame into clean row dicts."""
    if raw_df is None or raw_df.empty:
        raise ValueError(f"Empty historical dataset returned for ticker {ticker}.")

    df = raw_df.copy()
    if isinstance(df.columns, pd.MultiIndex):
        # Handle MultiIndex columns if yfinance returns (field, ticker)
        if ticker in df.columns.get_level_values(-1):
            df = df.xs(ticker, axis=1, level=-1)
        else:
            df.columns = [col[0] if isinstance(col, tuple) else col for col in df.columns]

    df = df.reset_index()
    col_map = {str(c).strip().lower().replace(" ", "_"): c for c in df.columns}
    date_col = col_map.get("date") or col_map.get("datetime")
    close_col = col_map.get("close")
    adj_col = col_map.get("adj_close") or col_map.get("adjusted_close") or close_col

    if not date_col or not close_col:
        raise ValueError(
            f"Required columns (Date, Close) missing for ticker {ticker}. Columns: {list(df.columns)}"
        )

    open_col = col_map.get("open")
    high_col = col_map.get("high")
    low_col = col_map.get("low")
    vol_col = col_map.get("volume")

    seen_dates: set[date] = set()
    cleaned_rows: list[dict[str, Any]] = []

    for _, row in df.iterrows():
        raw_dt = row[date_col]
        if pd.isna(raw_dt):
            continue
        ts = pd.Timestamp(raw_dt)
        if ts.tzinfo is not None:
            ts = ts.tz_convert("America/New_York").tz_localize(None)
        market_date = ts.date()
        if market_date in seen_dates:
            continue

        close_dec = _to_decimal(row[close_col])
        adj_dec = _to_decimal(row[adj_col]) if adj_col else close_dec
        if close_dec is None or adj_dec is None:
            # Never silently fill missing market prices with 0 or interpolate
            continue

        seen_dates.add(market_date)
        cleaned_rows.append(
            {
                "price_date": market_date,
                "open_price": _to_decimal(row[open_col]) if open_col else None,
                "high_price": _to_decimal(row[high_col]) if high_col else None,
                "low_price": _to_decimal(row[low_col]) if low_col else None,
                "close_price": close_dec,
                "adjusted_close": adj_dec,
                "volume": _to_int(row[vol_col]) if vol_col else None,
            }
        )

    if not cleaned_rows:
        raise ValueError(f"No valid positive price observations remained after validation for {ticker}.")

    cleaned_rows.sort(key=lambda r: r["price_date"])
    return cleaned_rows


def fetch_yfinance_history(
    ticker: str,
    period: str = "1y",
    max_retries: int = 3,
    retry_delay_seconds: float = 1.5,
) -> pd.DataFrame:
    """Fetch daily historical prices from Yahoo Finance with transient retry handling."""
    last_error: Exception | None = None
    for attempt in range(1, max_retries + 1):
        try:
            tk = yf.Ticker(ticker)
            df = tk.history(period=period, interval="1d", auto_adjust=False)
            if df is not None and not df.empty:
                return df
            last_error = ValueError(f"Empty history returned on attempt {attempt} for {ticker}.")
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            logger.warning(
                "Attempt %d/%d failed fetching %s: %s", attempt, max_retries, ticker, exc
            )
        if attempt < max_retries:
            time.sleep(retry_delay_seconds * attempt)

    raise RuntimeError(
        f"Failed to fetch Yahoo Finance data for {ticker} after {max_retries} attempts: {last_error}"
    )


def upsert_historical_prices(db: Session, stock_id: int, rows: list[dict[str, Any]]) -> int:
    """Idempotently upsert normalized price observations into historical_prices."""
    if not rows:
        return 0

    payload = [{"stock_id": stock_id, **row} for row in rows]
    stmt = pg_insert(HistoricalPrice).values(payload)
    update_stmt = stmt.on_conflict_do_update(
        constraint="uq_historical_prices_stock_date",
        set_={
            "open_price": stmt.excluded.open_price,
            "high_price": stmt.excluded.high_price,
            "low_price": stmt.excluded.low_price,
            "close_price": stmt.excluded.close_price,
            "adjusted_close": stmt.excluded.adjusted_close,
            "volume": stmt.excluded.volume,
        },
    )
    db.execute(update_stmt)
    return len(payload)


def collect_market_data(
    db: Session,
    tickers: list[str] | None = None,
    period: str = "1y",
    fetcher: Callable[[str, str], pd.DataFrame] | None = None,
) -> list[TickerCollectionResult]:
    """Collect, validate, and upsert daily historical prices for supported stocks."""
    stmt = select(Stock).order_by(Stock.ticker)
    if tickers:
        normalized = [t.strip().upper() for t in tickers if t.strip()]
        stmt = stmt.where(Stock.ticker.in_(normalized))

    stocks = list(db.scalars(stmt).all())
    if not stocks:
        raise ValueError("No matching stocks found in database. Seed the stock universe first.")

    fetch_fn = fetcher or (lambda t, p: fetch_yfinance_history(t, period=p))
    results: list[TickerCollectionResult] = []

    for stock in stocks:
        started_at = datetime.now(timezone.utc)
        try:
            raw_df = fetch_fn(stock.ticker, period)
            rows = normalize_yfinance_frame(raw_df, stock.ticker)
            count = upsert_historical_prices(db, stock.id, rows)
            completed_at = datetime.now(timezone.utc)
            db.add(
                DataIngestionLog(
                    ticker=stock.ticker,
                    records_collected=count,
                    status="SUCCESS",
                    error_message=None,
                    collection_started_at=started_at,
                    collection_completed_at=completed_at,
                )
            )
            db.commit()
            results.append(
                TickerCollectionResult(
                    ticker=stock.ticker,
                    status="SUCCESS",
                    records_collected=count,
                )
            )
        except Exception as exc:  # noqa: BLE001
            db.rollback()
            completed_at = datetime.now(timezone.utc)
            err_msg = str(exc)[:1000]
            db.add(
                DataIngestionLog(
                    ticker=stock.ticker,
                    records_collected=0,
                    status="FAILED",
                    error_message=err_msg,
                    collection_started_at=started_at,
                    collection_completed_at=completed_at,
                )
            )
            db.commit()
            results.append(
                TickerCollectionResult(
                    ticker=stock.ticker,
                    status="FAILED",
                    records_collected=0,
                    error_message=err_msg,
                )
            )

    return results
