from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class RiskMetricsResponse(BaseModel):
    portfolio_id: int
    annualized_volatility_pct: float | None
    max_drawdown_pct: float | None
    peak_date: date | None
    trough_date: date | None
    best_daily_return_pct: float | None
    worst_daily_return_pct: float | None
    observation_start: date | None
    observation_end: date | None
    observation_count: int
    annualization_trading_days: int
    data_completeness_pct: float
    missing_tickers: list[str]


class StockExposureResponse(BaseModel):
    ticker: str
    company_name: str
    sector: str
    market_value: float
    weight_pct: float


class SectorExposureResponse(BaseModel):
    sector: str
    market_value: float
    weight_pct: float
    stock_count: int


class ExposureResponse(BaseModel):
    portfolio_id: int
    stock_exposures: list[StockExposureResponse]
    sector_exposures: list[SectorExposureResponse]
    largest_sector: SectorExposureResponse | None
    largest_holding: StockExposureResponse | None
    top_3_weight_pct: float
    hhi: float
    concentration_observations: list[str]


class CorrelationResponse(BaseModel):
    portfolio_id: int
    tickers: list[str]
    matrix: list[list[float | None]]
    observation_count: int
    start_date: date | None
    end_date: date | None


class StressTestRequest(BaseModel):
    portfolio_id: int | None = None
    scenario_type: Literal["market_wide", "individual_stock"]
    decline_pct: float = Field(..., gt=0.0, le=100.0)
    ticker: str | None = Field(default=None, max_length=16)

    @field_validator("ticker")
    @classmethod
    def normalize_ticker(cls, v: str | None) -> str | None:
        if v is None:
            return None
        cleaned = v.strip().upper()
        return cleaned or None


class StressTestResponse(BaseModel):
    portfolio_id: int
    is_hypothetical: bool
    scenario_type: Literal["market_wide", "individual_stock"]
    decline_pct: float
    affected_ticker: str | None
    original_portfolio_value: float
    estimated_loss: float
    revised_portfolio_value: float
    portfolio_change_pct: float
    affected_holding_value: float | None
    disclaimer: str
