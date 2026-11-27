from __future__ import annotations

import sys
from datetime import timedelta
from decimal import Decimal
from pathlib import Path

from sqlalchemy import desc, select
from sqlalchemy.orm import Session

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.db.session import get_session_factory
from app.models.historical_price import HistoricalPrice
from app.models.holding import PortfolioHolding
from app.models.portfolio import Portfolio
from app.models.stock import Stock
from app.services.market_data.universe import (
    SAMPLE_HOLDINGS_SPEC,
    SAMPLE_PORTFOLIO_DESCRIPTION,
    SAMPLE_PORTFOLIO_NAME,
)


def seed_sample_portfolio(db: Session) -> Portfolio:
    portfolio = db.scalar(select(Portfolio).where(Portfolio.name == SAMPLE_PORTFOLIO_NAME))
    if portfolio is None:
        portfolio = Portfolio(
            name=SAMPLE_PORTFOLIO_NAME,
            description=SAMPLE_PORTFOLIO_DESCRIPTION,
            base_currency="USD",
            is_sample=True,
        )
        db.add(portfolio)
        db.flush()

    existing_holdings = db.scalars(
        select(PortfolioHolding).where(PortfolioHolding.portfolio_id == portfolio.id)
    ).all()
    if existing_holdings:
        db.commit()
        return portfolio

    for ticker, quantity_str, days_back in SAMPLE_HOLDINGS_SPEC:
        stock = db.scalar(select(Stock).where(Stock.ticker == ticker))
        if stock is None:
            raise RuntimeError(f"Stock {ticker} not found. Run seed_stocks.py first.")

        latest_price_row = db.scalar(
            select(HistoricalPrice)
            .where(HistoricalPrice.stock_id == stock.id)
            .order_by(desc(HistoricalPrice.price_date))
            .limit(1)
        )
        if latest_price_row is None:
            raise RuntimeError(
                f"No historical prices found for {ticker}. Run collect_market_data.py first."
            )

        target_date = latest_price_row.price_date - timedelta(days=days_back)
        grounded_row = db.scalar(
            select(HistoricalPrice)
            .where(
                HistoricalPrice.stock_id == stock.id,
                HistoricalPrice.price_date <= target_date,
            )
            .order_by(desc(HistoricalPrice.price_date))
            .limit(1)
        )
        if grounded_row is None:
            grounded_row = db.scalar(
                select(HistoricalPrice)
                .where(HistoricalPrice.stock_id == stock.id)
                .order_by(HistoricalPrice.price_date.asc())
                .limit(1)
            )

        db.add(
            PortfolioHolding(
                portfolio_id=portfolio.id,
                stock_id=stock.id,
                quantity=Decimal(quantity_str),
                purchase_price=grounded_row.adjusted_close,
                purchase_date=grounded_row.price_date,
            )
        )

    db.commit()
    return portfolio


def main() -> None:
    session_factory = get_session_factory()
    with session_factory() as db:
        portfolio = seed_sample_portfolio(db)
        holdings = db.scalars(
            select(PortfolioHolding).where(PortfolioHolding.portfolio_id == portfolio.id)
        ).all()
        print(
            f"Sample portfolio '{portfolio.name}' (id={portfolio.id}) ready with {len(holdings)} holdings."
        )


if __name__ == "__main__":
    main()
