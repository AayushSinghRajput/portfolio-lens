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
from app.services.analytics.service import get_active_portfolio


def list_supported_stocks(db: Session) -> list[dict]:
    stocks = db.scalars(select(Stock).order_by(Stock.ticker.asc())).all()
    results: list[dict] = []
    for stock in stocks:
        count = db.scalar(
            select(func.count(HistoricalPrice.id)).where(HistoricalPrice.stock_id == stock.id)
        ) or 0
        latest = db.scalar(
            select(HistoricalPrice)
            .where(HistoricalPrice.stock_id == stock.id)
            .order_by(desc(HistoricalPrice.price_date))
            .limit(1)
        )
        results.append(
            {
                "id": stock.id,
                "ticker": stock.ticker,
                "company_name": stock.company_name,
                "sector": stock.sector,
                "industry": stock.industry,
                "exchange": stock.exchange,
                "currency": stock.currency,
                "latest_price": float(latest.adjusted_close) if latest else None,
                "latest_price_date": latest.price_date if latest else None,
                "observations_count": int(count),
            }
        )
    return results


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
    return holding


def delete_holding(db: Session, holding_id: int) -> None:
    holding = db.get(PortfolioHolding, holding_id)
    if holding is None:
        raise LookupError(f"Holding {holding_id} not found.")
    db.delete(holding)
    db.commit()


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
