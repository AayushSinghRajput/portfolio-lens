from __future__ import annotations

import csv
import io
from dataclasses import asdict
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.portfolio import (
    HoldingCreateRequest,
    HoldingUpdateRequest,
    HoldingValuationResponse,
    PerformancePointResponse,
    PortfolioPerformanceResponse,
    PortfolioResponse,
    PortfolioSummaryResponse,
    StockResponse,
)
from app.services.analytics.cache import get_cached, set_cached
from app.services.analytics.metrics import (
    compute_exposure,
    compute_historical_performance,
    compute_portfolio_valuation,
    compute_risk_metrics,
)
from app.services.analytics.service import (
    get_active_portfolio,
    get_portfolio_performance,
    get_portfolio_valuation,
    load_holding_inputs,
    load_latest_prices,
    load_price_matrix,
)
from app.services.portfolio.service import (
    create_holding,
    delete_holding,
    get_grounded_price_for_date,
    list_supported_stocks,
    update_holding,
)

router = APIRouter(prefix="/api", tags=["Portfolio & Holdings"])


@router.get("/stocks", response_model=list[StockResponse])
def get_stocks(db: Session = Depends(get_db)) -> list[StockResponse]:
    return [StockResponse(**item) for item in list_supported_stocks(db)]


@router.get("/stocks/{ticker}/grounded-price")
def get_stock_grounded_price(
    ticker: str,
    target_date: date = Query(..., description="Purchase date to ground against historical prices"),
    db: Session = Depends(get_db),
) -> dict:
    found = get_grounded_price_for_date(db, ticker, target_date)
    if found is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No historical price available for {ticker.upper()} on or before {target_date}.",
        )
    matched_date, price = found
    return {
        "ticker": ticker.upper(),
        "requested_date": target_date.isoformat(),
        "matched_date": matched_date.isoformat(),
        "adjusted_close": float(price),
    }


@router.get("/portfolio", response_model=PortfolioResponse)
def get_portfolio(
    portfolio_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
) -> PortfolioResponse:
    try:
        portfolio = get_active_portfolio(db, portfolio_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return PortfolioResponse.model_validate(portfolio)


@router.get("/portfolio/summary", response_model=PortfolioSummaryResponse)
def get_summary(
    portfolio_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
) -> PortfolioSummaryResponse:
    cache_key = ("summary_response", portfolio_id)
    cached = get_cached(cache_key)
    if cached is not None:
        return cached

    try:
        portfolio = get_active_portfolio(db, portfolio_id)
        holdings = load_holding_inputs(db, portfolio.id)
        tickers = sorted({h.ticker for h in holdings})
        latest_prices = load_latest_prices(db, tickers)
        price_matrix = load_price_matrix(db, tickers)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc

    valuation = compute_portfolio_valuation(holdings, latest_prices)
    perf = compute_historical_performance(holdings, price_matrix)
    risk = compute_risk_metrics(perf)
    exposure = compute_exposure(valuation)

    set_cached(("valuation", portfolio.id), (portfolio, valuation))
    set_cached(("performance", portfolio.id), (portfolio, perf))
    set_cached(("risk", portfolio.id), (portfolio, risk))
    set_cached(("exposure", portfolio.id), (portfolio, exposure))

    response = PortfolioSummaryResponse(
        portfolio=PortfolioResponse.model_validate(portfolio),
        total_market_value=valuation.total_market_value,
        total_invested_capital=valuation.total_invested_capital,
        unrealized_pl=valuation.unrealized_pl,
        total_return_pct=valuation.total_return_pct,
        latest_daily_return_pct=perf.latest_daily_return_pct,
        holdings_count=valuation.holdings_count,
        as_of_date=valuation.as_of_date,
        annualized_volatility_pct=risk.annualized_volatility_pct,
        max_drawdown_pct=risk.max_drawdown_pct,
        largest_holding_ticker=(
            exposure.largest_holding.ticker if exposure.largest_holding else None
        ),
        largest_holding_weight_pct=(
            exposure.largest_holding.weight_pct if exposure.largest_holding else None
        ),
        largest_sector_name=(
            exposure.largest_sector.sector if exposure.largest_sector else None
        ),
        largest_sector_weight_pct=(
            exposure.largest_sector.weight_pct if exposure.largest_sector else None
        ),
        missing_price_tickers=valuation.missing_price_tickers,
        is_sample_data=portfolio.is_sample,
    )
    return set_cached(cache_key, response)


@router.get("/portfolio/performance", response_model=PortfolioPerformanceResponse)
def get_performance(
    portfolio_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
) -> PortfolioPerformanceResponse:
    try:
        portfolio, perf = get_portfolio_performance(db, portfolio_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc

    return PortfolioPerformanceResponse(
        portfolio_id=portfolio.id,
        portfolio_name=portfolio.name,
        start_date=perf.start_date,
        end_date=perf.end_date,
        aligned_observations=perf.aligned_observations,
        total_raw_dates=perf.total_raw_dates,
        latest_daily_return_pct=perf.latest_daily_return_pct,
        period_return_pct=perf.period_return_pct,
        missing_tickers=perf.missing_tickers,
        methodology_note=perf.methodology_note,
        points=[PerformancePointResponse(**asdict(p)) for p in perf.points],
    )


@router.get("/portfolio/holdings", response_model=list[HoldingValuationResponse])
def list_holdings(
    portfolio_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[HoldingValuationResponse]:
    try:
        _, valuation = get_portfolio_valuation(db, portfolio_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return [HoldingValuationResponse(**asdict(h)) for h in valuation.holdings]


@router.post(
    "/portfolio/holdings",
    response_model=HoldingValuationResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_holding(
    payload: HoldingCreateRequest,
    portfolio_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
) -> HoldingValuationResponse:
    try:
        holding = create_holding(db, payload, portfolio_id)
        _, valuation = get_portfolio_valuation(db, holding.portfolio_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    created_item = next(
        (h for h in valuation.holdings if h.holding_id == holding.id), None
    )
    if created_item is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Holding created but failed to compute valuation.",
        )
    return HoldingValuationResponse(**asdict(created_item))


@router.put("/portfolio/holdings/{holding_id}", response_model=HoldingValuationResponse)
def edit_holding(
    holding_id: int,
    payload: HoldingUpdateRequest,
    db: Session = Depends(get_db),
) -> HoldingValuationResponse:
    try:
        holding = update_holding(db, holding_id, payload)
        _, valuation = get_portfolio_valuation(db, holding.portfolio_id)
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    updated_item = next(
        (h for h in valuation.holdings if h.holding_id == holding.id), None
    )
    if updated_item is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Holding updated but failed to compute valuation.",
        )
    return HoldingValuationResponse(**asdict(updated_item))


@router.delete("/portfolio/holdings/{holding_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_holding(holding_id: int, db: Session = Depends(get_db)) -> Response:
    try:
        delete_holding(db, holding_id)
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/portfolio/export")
def export_portfolio_csv(
    portfolio_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
) -> Response:
    try:
        portfolio, valuation = get_portfolio_valuation(db, portfolio_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        [
            "Portfolio",
            "Ticker",
            "Company",
            "Sector",
            "Shares",
            "Purchase Price (USD)",
            "Purchase Date",
            "Latest Price (USD)",
            "Latest Price Date",
            "Invested Value (USD)",
            "Market Value (USD)",
            "Unrealized P/L (USD)",
            "Unrealized Return (%)",
            "Portfolio Weight (%)",
        ]
    )
    for h in valuation.holdings:
        writer.writerow(
            [
                portfolio.name,
                h.ticker,
                h.company_name,
                h.sector,
                f"{h.quantity:.4f}",
                f"{h.purchase_price:.4f}",
                h.purchase_date.isoformat(),
                f"{h.latest_price:.4f}" if h.latest_price is not None else "",
                h.latest_price_date.isoformat() if h.latest_price_date else "",
                f"{h.invested_value:.2f}",
                f"{h.market_value:.2f}",
                f"{h.unrealized_pl:.2f}",
                f"{h.unrealized_pl_pct:.2f}",
                f"{h.weight_pct:.2f}",
            ]
        )

    return Response(
        content=buf.getvalue(),
        media_type="text/csv",
        headers={
            "Content-Disposition": 'attachment; filename="portfoliolens-holdings.csv"'
        },
    )
