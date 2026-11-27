from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class StockResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ticker: str
    company_name: str
    sector: str
    industry: str
    exchange: str
    currency: str
    latest_price: float | None = None
    latest_price_date: date | None = None
    observations_count: int = 0


class PortfolioResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
    base_currency: str
    is_sample: bool
    created_at: datetime
    updated_at: datetime


class HoldingValuationResponse(BaseModel):
    holding_id: int
    ticker: str
    company_name: str
    sector: str
    quantity: float
    purchase_price: float
    purchase_date: date
    latest_price: float | None
    latest_price_date: date | None
    invested_value: float
    market_value: float
    unrealized_pl: float
    unrealized_pl_pct: float
    weight_pct: float


class HoldingCreateRequest(BaseModel):
    ticker: str = Field(..., min_length=1, max_length=16)
    quantity: Decimal = Field(..., gt=Decimal("0"), le=Decimal("10000000"))
    purchase_price: Decimal = Field(..., gt=Decimal("0"), le=Decimal("10000000"))
    purchase_date: date

    @field_validator("ticker")
    @classmethod
    def normalize_ticker(cls, v: str) -> str:
        return v.strip().upper()

    @field_validator("purchase_date")
    @classmethod
    def validate_purchase_date(cls, v: date) -> date:
        if v > date.today():
            raise ValueError("Purchase date cannot be in the future.")
        return v


class HoldingUpdateRequest(BaseModel):
    quantity: Decimal = Field(..., gt=Decimal("0"), le=Decimal("10000000"))
    purchase_price: Decimal = Field(..., gt=Decimal("0"), le=Decimal("10000000"))
    purchase_date: date

    @field_validator("purchase_date")
    @classmethod
    def validate_purchase_date(cls, v: date) -> date:
        if v > date.today():
            raise ValueError("Purchase date cannot be in the future.")
        return v


class PortfolioSummaryResponse(BaseModel):
    portfolio: PortfolioResponse
    total_market_value: float
    total_invested_capital: float
    unrealized_pl: float
    total_return_pct: float
    latest_daily_return_pct: float | None
    holdings_count: int
    as_of_date: date | None
    annualized_volatility_pct: float | None
    max_drawdown_pct: float | None
    largest_holding_ticker: str | None
    largest_holding_weight_pct: float | None
    largest_sector_name: str | None
    largest_sector_weight_pct: float | None
    missing_price_tickers: list[str]
    is_sample_data: bool = True


class PerformancePointResponse(BaseModel):
    snapshot_date: date
    market_value: float
    invested_value: float
    daily_return_pct: float | None
    cumulative_return_pct: float
    drawdown_pct: float


class PortfolioPerformanceResponse(BaseModel):
    portfolio_id: int
    portfolio_name: str
    start_date: date | None
    end_date: date | None
    aligned_observations: int
    total_raw_dates: int
    latest_daily_return_pct: float | None
    period_return_pct: float | None
    missing_tickers: list[str]
    methodology_note: str
    points: list[PerformancePointResponse]
