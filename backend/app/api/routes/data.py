from __future__ import annotations

from dataclasses import asdict

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.historical_price import HistoricalPrice
from app.models.ingestion_log import DataIngestionLog
from app.models.stock import Stock
from app.schemas.data import (
    DataCollectRequest,
    DataCollectResponse,
    DataStatusResponse,
    TickerCollectResultResponse,
    TickerDataStatus,
)
from app.services.market_data.collector import collect_market_data

router = APIRouter(prefix="/api/data", tags=["Market Data"])


@router.get("/status", response_model=DataStatusResponse)
def get_data_status(db: Session = Depends(get_db)) -> DataStatusResponse:
    stocks = db.scalars(select(Stock).order_by(Stock.ticker.asc())).all()
    total_rows = int(db.scalar(select(func.count(HistoricalPrice.id))) or 0)
    latest_global_date = db.scalar(select(func.max(HistoricalPrice.price_date)))

    ticker_statuses: list[TickerDataStatus] = []
    for stock in stocks:
        stats = db.execute(
            select(
                func.count(HistoricalPrice.id),
                func.min(HistoricalPrice.price_date),
                func.max(HistoricalPrice.price_date),
            ).where(HistoricalPrice.stock_id == stock.id)
        ).one()
        obs_count, first_dt, latest_dt = int(stats[0] or 0), stats[1], stats[2]

        latest_price_row = db.scalar(
            select(HistoricalPrice)
            .where(HistoricalPrice.stock_id == stock.id)
            .order_by(desc(HistoricalPrice.price_date))
            .limit(1)
        )
        latest_log = db.scalar(
            select(DataIngestionLog)
            .where(DataIngestionLog.ticker == stock.ticker)
            .order_by(desc(DataIngestionLog.collection_completed_at))
            .limit(1)
        )

        ticker_statuses.append(
            TickerDataStatus(
                ticker=stock.ticker,
                company_name=stock.company_name,
                sector=stock.sector,
                observations_count=obs_count,
                first_date=first_dt,
                latest_date=latest_dt,
                latest_adjusted_close=(
                    float(latest_price_row.adjusted_close) if latest_price_row else None
                ),
                last_ingestion_status=latest_log.status if latest_log else None,
                last_collected_at=(
                    latest_log.collection_completed_at if latest_log else None
                ),
                last_error_message=latest_log.error_message if latest_log else None,
            )
        )

    return DataStatusResponse(
        data_source="Yahoo Finance (yfinance)",
        mode="Historical Daily Observations",
        total_stocks=len(stocks),
        total_price_rows=total_rows,
        latest_market_date=latest_global_date,
        tickers=ticker_statuses,
    )


@router.post("/collect", response_model=DataCollectResponse)
def trigger_collection(
    payload: DataCollectRequest | None = None,
    db: Session = Depends(get_db),
) -> DataCollectResponse:
    req = payload or DataCollectRequest()
    try:
        results = collect_market_data(db, tickers=req.tickers, period=req.period)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    succeeded = sum(1 for r in results if r.status == "SUCCESS")
    failed = sum(1 for r in results if r.status != "SUCCESS")
    return DataCollectResponse(
        succeeded=succeeded,
        failed=failed,
        results=[TickerCollectResultResponse(**asdict(r)) for r in results],
    )
