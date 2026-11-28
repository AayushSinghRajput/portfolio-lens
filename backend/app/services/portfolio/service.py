from __future__ import annotations

from datetime import date
from decimal import Decimal

from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from app.models.historical_price import HistoricalPrice
from app.models.holding import PortfolioHolding
from app.models.portfolio import Portfolio
from app.models.stock import Stock
from app.schemas.portfolio import HoldingCreateRequest, HoldingUpdateRequest
from app.services.analytics.cache import get_cached, invalidate_all_caches, set_cached
from app.services.analytics.service import get_active_portfolio


def list_supported_stocks(db: Session) -> list[dict]:
    cache_key = ("stocks_list",)
    cached = get_cached(cache_key)
    if cached is not None:
        return cached

    stocks = db.scalars(select(Stock).order_by(Stock.ticker.asc())).all()
    counts_rows = db.execute(
        select(HistoricalPrice.stock_id, func.count(HistoricalPrice.id)).group_by(
            HistoricalPrice.stock_id
        )
    ).all()
    counts_map = {row[0]: int(row[1]) for row in counts_rows}

    latest_rows = db.execute(
        select(
            HistoricalPrice.stock_id,
            HistoricalPrice.price_date,
            HistoricalPrice.adjusted_close,
        )
        .distinct(HistoricalPrice.stock_id)
        .order_by(HistoricalPrice.stock_id.asc(), HistoricalPrice.price_date.desc())
    ).all()
    latest_map = {row[0]: (row[1], float(row[2])) for row in latest_rows}

    results: list[dict] = []
    for stock in stocks:
        latest_entry = latest_map.get(stock.id)
        results.append(
            {
                "id": stock.id,
                "ticker": stock.ticker,
                "company_name": stock.company_name,
                "sector": stock.sector,
                "industry": stock.industry,
                "exchange": stock.exchange,
                "currency": stock.currency,
                "latest_price": latest_entry[1] if latest_entry else None,
                "latest_price_date": latest_entry[0] if latest_entry else None,
                "observations_count": counts_map.get(stock.id, 0),
            }
        )
    return set_cached(cache_key, results)


def create_holding(
    db: Session, payload: HoldingCreateRequest, portfolio_id: int | None = None
) -> PortfolioHolding:
    portfolio = get_active_portfolio(db, portfolio_id)
    stock = db.scalar(select(Stock).where(Stock.ticker == payload.ticker))
    if stock is None:
        raise ValueError(
            f"Unsupported ticker '{payload.ticker}'. Only curated PortfolioLens universe tickers are allowed."
        )

    holding = PortfolioHolding(
        portfolio_id=portfolio.id,
        stock_id=stock.id,
        quantity=payload.quantity,
        purchase_price=payload.purchase_price,
        purchase_date=payload.purchase_date,
    )
    db.add(holding)
    db.commit()
    db.refresh(holding)
    invalidate_all_caches()
    return holding


def update_holding(
    db: Session, holding_id: int, payload: HoldingUpdateRequest
) -> PortfolioHolding:
    holding = db.get(PortfolioHolding, holding_id)
    if holding is None:
        raise LookupError(f"Holding {holding_id} not found.")

    holding.quantity = payload.quantity
    holding.purchase_price = payload.purchase_price
    holding.purchase_date = payload.purchase_date
    db.commit()
    db.refresh(holding)
    invalidate_all_caches()
    return holding


def delete_holding(db: Session, holding_id: int) -> None:
    holding = db.get(PortfolioHolding, holding_id)
    if holding is None:
        raise LookupError(f"Holding {holding_id} not found.")
    db.delete(holding)
    db.commit()
    invalidate_all_caches()


def get_grounded_price_for_date(
    db: Session, ticker: str, target_date: date
) -> tuple[date, Decimal] | None:
    stock = db.scalar(select(Stock).where(Stock.ticker == ticker.upper()))
    if stock is None:
        return None
    row = db.scalar(
        select(HistoricalPrice)
        .where(
            HistoricalPrice.stock_id == stock.id,
            HistoricalPrice.price_date <= target_date,
        )
        .order_by(desc(HistoricalPrice.price_date))
        .limit(1)
    )
    if row is None:
        return None
    return row.price_date, row.adjusted_close
