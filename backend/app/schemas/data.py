from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel, Field


class TickerDataStatus(BaseModel):
    ticker: str
    company_name: str
    sector: str
    observations_count: int
    first_date: date | None
    latest_date: date | None
    latest_adjusted_close: float | None
    last_ingestion_status: str | None
    last_collected_at: datetime | None
    last_error_message: str | None


class DataStatusResponse(BaseModel):
    data_source: str
    mode: str
    total_stocks: int
    total_price_rows: int
    latest_market_date: date | None
    tickers: list[TickerDataStatus]


class DataCollectRequest(BaseModel):
    tickers: list[str] | None = None
    period: str = Field(default="1y", pattern=r"^(1mo|3mo|6mo|1y|2y)$")


class TickerCollectResultResponse(BaseModel):
    ticker: str
    status: str
    records_collected: int
    error_message: str | None = None


class DataCollectResponse(BaseModel):
    succeeded: int
    failed: int
    results: list[TickerCollectResultResponse]
