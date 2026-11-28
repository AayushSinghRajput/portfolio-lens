from __future__ import annotations

from datetime import date
from decimal import Decimal

import pandas as pd
from sqlalchemy import desc, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session, joinedload

from app.models.historical_price import HistoricalPrice
from app.models.holding import PortfolioHolding
from app.models.portfolio import Portfolio
from app.models.snapshot import PortfolioSnapshot
from app.models.stock import Stock
from app.services.analytics.cache import get_cached, set_cached
from app.services.analytics.metrics import (
    CorrelationResult,
    ExposureResult,
    HistoricalPerformanceResult,
    HoldingInput,
    PortfolioValuationResult,
    RiskMetricsResult,
    StressTestResult,
    compute_correlation_matrix,
    compute_exposure,
    compute_historical_performance,
    compute_portfolio_valuation,
    compute_risk_metrics,
    compute_stress_test,
)


def get_active_portfolio(db: Session, portfolio_id: int | None = None) -> Portfolio:
    if portfolio_id is not None:
        portfolio = db.get(Portfolio, portfolio_id)
    else:
        portfolio = db.scalar(select(Portfolio).order_by(Portfolio.id.asc()).limit(1))
    if portfolio is None:
        raise ValueError("Portfolio not found. Seed the sample portfolio first.")
    return portfolio


def load_holding_inputs(db: Session, portfolio_id: int) -> list[HoldingInput]:
    rows = db.scalars(
        select(PortfolioHolding)
        .options(joinedload(PortfolioHolding.stock))
        .where(PortfolioHolding.portfolio_id == portfolio_id)
        .order_by(PortfolioHolding.id.asc())
    ).all()
    return [
        HoldingInput(
            holding_id=row.id,
            ticker=row.stock.ticker,
            company_name=row.stock.company_name,
            sector=row.stock.sector,
            quantity=row.quantity,
            purchase_price=row.purchase_price,
            purchase_date=row.purchase_date,
        )
        for row in rows
    ]


def load_latest_prices(
    db: Session, tickers: list[str]
) -> dict[str, tuple[date, Decimal]]:
    if not tickers:
        return {}
    stmt = (
        select(Stock.ticker, HistoricalPrice.price_date, HistoricalPrice.adjusted_close)
        .join(HistoricalPrice, HistoricalPrice.stock_id == Stock.id)
        .where(Stock.ticker.in_(tickers))
        .distinct(Stock.ticker)
        .order_by(Stock.ticker.asc(), HistoricalPrice.price_date.desc())
    )
    rows = db.execute(stmt).all()
    return {row[0]: (row[1], row[2]) for row in rows}


def load_price_matrix(db: Session, tickers: list[str]) -> pd.DataFrame:
    if not tickers:
        return pd.DataFrame()
    stmt = (
        select(Stock.ticker, HistoricalPrice.price_date, HistoricalPrice.adjusted_close)
        .join(HistoricalPrice, HistoricalPrice.stock_id == Stock.id)
        .where(Stock.ticker.in_(tickers))
        .order_by(HistoricalPrice.price_date.asc())
    )
    records = db.execute(stmt).all()
    if not records:
        return pd.DataFrame()

    df = pd.DataFrame(records, columns=["ticker", "price_date", "adjusted_close"])
    df["price_date"] = pd.to_datetime(df["price_date"])
    df["adjusted_close"] = pd.to_numeric(df["adjusted_close"], errors="coerce")
    pivoted = df.pivot_table(
        index="price_date", columns="ticker", values="adjusted_close", aggfunc="last"
    )
    return pivoted.sort_index()


def sync_portfolio_snapshots(
    db: Session, portfolio_id: int, perf: HistoricalPerformanceResult
) -> int:
    """Persist computed daily historical portfolio snapshots idempotently."""
    if not perf.points:
        return 0
    payload = [
        {
            "portfolio_id": portfolio_id,
            "snapshot_date": p.snapshot_date,
            "market_value": Decimal(str(p.market_value)),
            "invested_value": Decimal(str(p.invested_value)),
            "daily_return": (
                Decimal(str(round(p.daily_return_pct / 100.0, 8)))
                if p.daily_return_pct is not None
                else None
            ),
        }
        for p in perf.points
    ]
    stmt = pg_insert(PortfolioSnapshot).values(payload)
    upsert = stmt.on_conflict_do_update(
        constraint="uq_portfolio_snapshots_portfolio_date",
        set_={
            "market_value": stmt.excluded.market_value,
            "invested_value": stmt.excluded.invested_value,
            "daily_return": stmt.excluded.daily_return,
        },
    )
    db.execute(upsert)
    db.commit()
    return len(payload)


def get_portfolio_valuation(
    db: Session, portfolio_id: int | None = None
) -> tuple[Portfolio, PortfolioValuationResult]:
    cache_key = ("valuation", portfolio_id)
    cached = get_cached(cache_key)
    if cached is not None:
        return cached

    portfolio = get_active_portfolio(db, portfolio_id)
    holdings = load_holding_inputs(db, portfolio.id)
    tickers = sorted({h.ticker for h in holdings})
    latest_prices = load_latest_prices(db, tickers)
    valuation = compute_portfolio_valuation(holdings, latest_prices)
    return set_cached(cache_key, (portfolio, valuation))


def get_portfolio_performance(
    db: Session, portfolio_id: int | None = None, persist_snapshots: bool = False
) -> tuple[Portfolio, HistoricalPerformanceResult]:
    cache_key = ("performance", portfolio_id)
    if not persist_snapshots:
        cached = get_cached(cache_key)
        if cached is not None:
            return cached

    portfolio = get_active_portfolio(db, portfolio_id)
    holdings = load_holding_inputs(db, portfolio.id)
    tickers = sorted({h.ticker for h in holdings})
    price_matrix = load_price_matrix(db, tickers)
    perf = compute_historical_performance(holdings, price_matrix)
    if persist_snapshots and perf.points:
        sync_portfolio_snapshots(db, portfolio.id, perf)
    return set_cached(cache_key, (portfolio, perf))


def get_portfolio_risk(
    db: Session, portfolio_id: int | None = None
) -> tuple[Portfolio, RiskMetricsResult]:
    cache_key = ("risk", portfolio_id)
    cached = get_cached(cache_key)
    if cached is not None:
        return cached
    portfolio, perf = get_portfolio_performance(db, portfolio_id)
    return set_cached(cache_key, (portfolio, compute_risk_metrics(perf)))


def get_portfolio_exposure(
    db: Session, portfolio_id: int | None = None
) -> tuple[Portfolio, ExposureResult]:
    cache_key = ("exposure", portfolio_id)
    cached = get_cached(cache_key)
    if cached is not None:
        return cached
    portfolio, valuation = get_portfolio_valuation(db, portfolio_id)
    return set_cached(cache_key, (portfolio, compute_exposure(valuation)))


def get_portfolio_correlation(
    db: Session, portfolio_id: int | None = None, include_universe: bool = False
) -> tuple[Portfolio, CorrelationResult]:
    cache_key = ("correlation", portfolio_id, include_universe)
    cached = get_cached(cache_key)
    if cached is not None:
        return cached
    portfolio = get_active_portfolio(db, portfolio_id)
    if include_universe:
        tickers = list(db.scalars(select(Stock.ticker).order_by(Stock.ticker)).all())
    else:
        holdings = load_holding_inputs(db, portfolio.id)
        tickers = sorted({h.ticker for h in holdings})
    price_matrix = load_price_matrix(db, tickers)
    return set_cached(cache_key, (portfolio, compute_correlation_matrix(price_matrix)))


def run_portfolio_stress_test(
    db: Session,
    scenario_type: str,
    decline_pct: float,
    ticker: str | None = None,
    portfolio_id: int | None = None,
) -> tuple[Portfolio, StressTestResult]:
    portfolio, valuation = get_portfolio_valuation(db, portfolio_id)
    if scenario_type not in ("market_wide", "individual_stock"):
        raise ValueError("scenario_type must be 'market_wide' or 'individual_stock'.")
    result = compute_stress_test(
        valuation=valuation,
        scenario_type=scenario_type,  # type: ignore[arg-type]
        decline_pct=decline_pct,
        ticker=ticker,
    )
    return portfolio, result
