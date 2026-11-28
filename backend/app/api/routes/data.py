from __future__ import annotations

from dataclasses import asdict

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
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
from app.services.analytics.cache import get_cached, invalidate_all_caches, set_cached
from app.services.market_data.collector import collect_market_data

router = APIRouter(prefix="/api/data", tags=["Market Data"])


@router.get("/status", response_model=DataStatusResponse)
def get_data_status(db: Session = Depends(get_db)) -> DataStatusResponse:
    cache_key = ("data_status",)
    cached = get_cached(cache_key)
    if cached is not None:
        return cached

    stocks = db.scalars(select(Stock).order_by(Stock.ticker.asc())).all()

    agg_rows = db.execute(
        select(
            HistoricalPrice.stock_id,
            func.count(HistoricalPrice.id),
            func.min(HistoricalPrice.price_date),
            func.max(HistoricalPrice.price_date),
        ).group_by(HistoricalPrice.stock_id)
    ).all()
    agg_map = {
        row[0]: (int(row[1] or 0), row[2], row[3]) for row in agg_rows
    }

    latest_price_rows = db.execute(
        select(HistoricalPrice.stock_id, HistoricalPrice.adjusted_close)
        .distinct(HistoricalPrice.stock_id)
        .order_by(HistoricalPrice.stock_id.asc(), HistoricalPrice.price_date.desc())
    ).all()
    latest_price_map = {row[0]: float(row[1]) for row in latest_price_rows}

    latest_log_rows = db.scalars(
        select(DataIngestionLog)
        .distinct(DataIngestionLog.ticker)
        .order_by(
            DataIngestionLog.ticker.asc(),
            DataIngestionLog.collection_completed_at.desc(),
        )
    ).all()
    latest_log_map = {log.ticker: log for log in latest_log_rows}

    total_rows = sum(v[0] for v in agg_map.values())
    latest_dates = [v[2] for v in agg_map.values() if v[2] is not None]
    latest_global_date = max(latest_dates) if latest_dates else None

    ticker_statuses: list[TickerDataStatus] = []
    for stock in stocks:
        obs_count, first_dt, latest_dt = agg_map.get(stock.id, (0, None, None))
        latest_log = latest_log_map.get(stock.ticker)

        ticker_statuses.append(
            TickerDataStatus(
                ticker=stock.ticker,
                company_name=stock.company_name,
                sector=stock.sector,
                observations_count=obs_count,
                first_date=first_dt,
                latest_date=latest_dt,
                latest_adjusted_close=latest_price_map.get(stock.id),
                last_ingestion_status=latest_log.status if latest_log else None,
                last_collected_at=(
                    latest_log.collection_completed_at if latest_log else None
                ),
                last_error_message=latest_log.error_message if latest_log else None,
            )
        )

    return set_cached(
        cache_key,
        DataStatusResponse(
            data_source="Yahoo Finance (yfinance)",
            mode="Historical Daily Observations",
            total_stocks=len(stocks),
            total_price_rows=total_rows,
            latest_market_date=latest_global_date,
            tickers=ticker_statuses,
        ),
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

    invalidate_all_caches()
    succeeded = sum(1 for r in results if r.status == "SUCCESS")
    failed = sum(1 for r in results if r.status != "SUCCESS")
    return DataCollectResponse(
        succeeded=succeeded,
        failed=failed,
        results=[TickerCollectResultResponse(**asdict(r)) for r in results],
    )
