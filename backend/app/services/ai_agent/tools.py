from __future__ import annotations

from dataclasses import asdict
from typing import Any, Literal

import numpy as np
import pandas as pd
from pydantic import BaseModel, Field, ValidationError, field_validator
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.stock import Stock
from app.services.analytics.metrics import TRADING_DAYS_PER_YEAR
from app.services.analytics.service import (
    get_portfolio_exposure,
    get_portfolio_risk,
    get_portfolio_valuation,
    load_price_matrix,
    run_portfolio_stress_test,
)
from app.services.market_data.universe import SUPPORTED_TICKERS


class PortfolioIdArgs(BaseModel):
    portfolio_id: int | None = Field(default=None, ge=1)


class RunStressTestToolArgs(BaseModel):
    portfolio_id: int | None = Field(default=None, ge=1)
    scenario_type: Literal["market_wide", "individual_stock"]
    ticker: str | None = Field(default=None, max_length=16)
    decline_percentage: float = Field(..., gt=0.0, le=100.0)

    @field_validator("ticker")
    @classmethod
    def validate_ticker(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip().upper()
        if not cleaned:
            return None
        if cleaned not in SUPPORTED_TICKERS:
            raise ValueError(
                f"Ticker '{cleaned}' is not in the supported 10-stock universe: {sorted(SUPPORTED_TICKERS)}."
            )
        return cleaned


class CompareHoldingsToolArgs(BaseModel):
    portfolio_id: int | None = Field(default=None, ge=1)
    ticker_a: str = Field(..., min_length=1, max_length=16)
    ticker_b: str = Field(..., min_length=1, max_length=16)

    @field_validator("ticker_a", "ticker_b")
    @classmethod
    def validate_supported_ticker(cls, value: str) -> str:
        cleaned = value.strip().upper()
        if cleaned not in SUPPORTED_TICKERS:
            raise ValueError(
                f"Ticker '{cleaned}' is not supported. Allowed tickers: {sorted(SUPPORTED_TICKERS)}."
            )
        return cleaned


def _single_stock_stats(series: pd.Series) -> dict[str, Any]:
    clean = series.dropna()
    clean = clean[clean > 0]
    if len(clean) < 2:
        return {
            "observations": int(len(clean)),
            "historical_return_pct": None,
            "annualized_volatility_pct": None,
            "max_drawdown_pct": None,
        }
    returns = clean.pct_change().dropna()
    total_ret = (float(clean.iloc[-1]) - float(clean.iloc[0])) / float(clean.iloc[0]) * 100.0
    ann_vol = (
        float(np.std(returns.to_numpy(dtype=float), ddof=1) * np.sqrt(TRADING_DAYS_PER_YEAR) * 100.0)
        if len(returns) >= 2
        else None
    )
    peaks = clean.cummax()
    max_dd = float(((clean - peaks) / peaks).min() * 100.0)
    return {
        "observations": int(len(clean)),
        "start_date": clean.index[0].date().isoformat(),
        "end_date": clean.index[-1].date().isoformat(),
        "start_price": round(float(clean.iloc[0]), 2),
        "latest_price": round(float(clean.iloc[-1]), 2),
        "historical_return_pct": round(total_ret, 2),
        "annualized_volatility_pct": round(ann_vol, 2) if ann_vol is not None else None,
        "max_drawdown_pct": round(max_dd, 2),
    }


def tool_get_portfolio_summary(db: Session, args: dict[str, Any]) -> dict[str, Any]:
    parsed = PortfolioIdArgs.model_validate(args)
    portfolio, valuation = get_portfolio_valuation(db, parsed.portfolio_id)
    return {
        "portfolio_id": portfolio.id,
        "portfolio_name": portfolio.name,
        "is_sample_data": portfolio.is_sample,
        "base_currency": portfolio.base_currency,
        "portfolio_value": valuation.total_market_value,
        "invested_capital": valuation.total_invested_capital,
        "unrealized_pl": valuation.unrealized_pl,
        "total_return_pct": valuation.total_return_pct,
        "holdings_count": valuation.holdings_count,
        "as_of_date": valuation.as_of_date.isoformat() if valuation.as_of_date else None,
        "holdings": [
            {
                "ticker": h.ticker,
                "company_name": h.company_name,
                "quantity": h.quantity,
                "market_value": h.market_value,
                "unrealized_pl": h.unrealized_pl,
                "weight_pct": h.weight_pct,
            }
            for h in valuation.holdings
        ],
    }


def tool_get_risk_metrics(db: Session, args: dict[str, Any]) -> dict[str, Any]:
    parsed = PortfolioIdArgs.model_validate(args)
    portfolio, risk = get_portfolio_risk(db, parsed.portfolio_id)
    return {
        "portfolio_id": portfolio.id,
        "annualized_volatility_pct": risk.annualized_volatility_pct,
        "max_drawdown_pct": risk.max_drawdown_pct,
        "peak_date": risk.peak_date.isoformat() if risk.peak_date else None,
        "trough_date": risk.trough_date.isoformat() if risk.trough_date else None,
        "best_daily_return_pct": risk.best_daily_return_pct,
        "worst_daily_return_pct": risk.worst_daily_return_pct,
        "observation_window": {
            "start_date": risk.observation_start.isoformat() if risk.observation_start else None,
            "end_date": risk.observation_end.isoformat() if risk.observation_end else None,
            "observation_count": risk.observation_count,
            "annualization_trading_days": risk.annualization_trading_days,
        },
        "data_completeness": {
            "completeness_pct": risk.data_completeness_pct,
            "missing_tickers": risk.missing_tickers,
        },
    }


def tool_get_sector_exposure(db: Session, args: dict[str, Any]) -> dict[str, Any]:
    parsed = PortfolioIdArgs.model_validate(args)
    portfolio, exp = get_portfolio_exposure(db, parsed.portfolio_id)
    return {
        "portfolio_id": portfolio.id,
        "sectors": [asdict(s) for s in exp.sector_exposures],
        "largest_sector": asdict(exp.largest_sector) if exp.largest_sector else None,
        "largest_holding": asdict(exp.largest_holding) if exp.largest_holding else None,
        "top_3_weight_pct": exp.top_3_weight_pct,
        "hhi": exp.hhi,
        "concentration_observations": exp.concentration_observations,
    }


def tool_run_stress_test(db: Session, args: dict[str, Any]) -> dict[str, Any]:
    parsed = RunStressTestToolArgs.model_validate(args)
    portfolio, res = run_portfolio_stress_test(
        db,
        scenario_type=parsed.scenario_type,
        decline_pct=parsed.decline_percentage,
        ticker=parsed.ticker,
        portfolio_id=parsed.portfolio_id,
    )
    return {
        "portfolio_id": portfolio.id,
        **asdict(res),
    }


def tool_compare_holdings(db: Session, args: dict[str, Any]) -> dict[str, Any]:
    parsed = CompareHoldingsToolArgs.model_validate(args)
    if parsed.ticker_a == parsed.ticker_b:
        raise ValueError("Provide two distinct ticker symbols to compare.")

    portfolio, valuation = get_portfolio_valuation(db, parsed.portfolio_id)
    held_map = {h.ticker: h for h in valuation.holdings}

    stocks = {
        s.ticker: s
        for s in db.scalars(
            select(Stock).where(Stock.ticker.in_([parsed.ticker_a, parsed.ticker_b]))
        ).all()
    }
    price_matrix = load_price_matrix(db, [parsed.ticker_a, parsed.ticker_b])

    stats: dict[str, Any] = {}
    for ticker in (parsed.ticker_a, parsed.ticker_b):
        stock = stocks.get(ticker)
        series = (
            price_matrix[ticker]
            if not price_matrix.empty and ticker in price_matrix.columns
            else pd.Series(dtype=float)
        )
        held = held_map.get(ticker)
        stats[ticker] = {
            "company_name": stock.company_name if stock else ticker,
            "sector": stock.sector if stock else None,
            "held_in_portfolio": held is not None,
            "portfolio_weight_pct": held.weight_pct if held else 0.0,
            "portfolio_unrealized_pl": held.unrealized_pl if held else None,
            **_single_stock_stats(series),
        }

    correlation: float | None = None
    overlapping_days = 0
    if (
        not price_matrix.empty
        and parsed.ticker_a in price_matrix.columns
        and parsed.ticker_b in price_matrix.columns
    ):
        pair_returns = (
            price_matrix[[parsed.ticker_a, parsed.ticker_b]]
            .dropna(how="any")
            .pct_change()
            .dropna(how="any")
        )
        overlapping_days = int(len(pair_returns))
        if overlapping_days >= 10:
            corr_val = pair_returns[parsed.ticker_a].corr(pair_returns[parsed.ticker_b])
            if pd.notna(corr_val):
                correlation = round(float(corr_val), 4)

    return {
        "portfolio_id": portfolio.id,
        "comparison": stats,
        "pairwise_return_correlation": correlation,
        "overlapping_return_days": overlapping_days,
    }


TOOL_DEFINITIONS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "get_portfolio_summary",
            "description": "Retrieve current portfolio market value, invested capital, unrealized P/L, total return %, and holdings breakdown.",
            "parameters": {
                "type": "object",
                "properties": {
                    "portfolio_id": {
                        "type": "integer",
                        "description": "Optional portfolio ID. Omit to use the active demo portfolio.",
                    }
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_risk_metrics",
            "description": "Retrieve annualized volatility (sqrt(252)), maximum drawdown, peak/trough dates, observation window, and data completeness.",
            "parameters": {
                "type": "object",
                "properties": {
                    "portfolio_id": {
                        "type": "integer",
                        "description": "Optional portfolio ID.",
                    }
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_sector_exposure",
            "description": "Retrieve sector allocation weights, largest sector, top holding, and portfolio concentration observations.",
            "parameters": {
                "type": "object",
                "properties": {
                    "portfolio_id": {
                        "type": "integer",
                        "description": "Optional portfolio ID.",
                    }
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_stress_test",
            "description": "Run a hypothetical market-wide or individual-stock decline stress test against the current portfolio.",
            "parameters": {
                "type": "object",
                "properties": {
                    "portfolio_id": {
                        "type": "integer",
                        "description": "Optional portfolio ID.",
                    },
                    "scenario_type": {
                        "type": "string",
                        "enum": ["market_wide", "individual_stock"],
                        "description": "Whether the shock applies across the entire portfolio or one held stock.",
                    },
                    "ticker": {
                        "type": "string",
                        "description": "Required ticker symbol when scenario_type is 'individual_stock'.",
                    },
                    "decline_percentage": {
                        "type": "number",
                        "description": "Hypothetical percentage decline between 0 and 100 (e.g. 10 for a 10% drop).",
                    },
                },
                "required": ["scenario_type", "decline_percentage"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "compare_holdings",
            "description": "Compare two supported stocks on historical return, annualized volatility, maximum drawdown, portfolio weight, and return correlation.",
            "parameters": {
                "type": "object",
                "properties": {
                    "portfolio_id": {
                        "type": "integer",
                        "description": "Optional portfolio ID.",
                    },
                    "ticker_a": {
                        "type": "string",
                        "description": "First supported ticker symbol (e.g. AAPL).",
                    },
                    "ticker_b": {
                        "type": "string",
                        "description": "Second supported ticker symbol (e.g. MSFT).",
                    },
                },
                "required": ["ticker_a", "ticker_b"],
            },
        },
    },
]

APPROVED_TOOL_HANDLERS = {
    "get_portfolio_summary": tool_get_portfolio_summary,
    "get_risk_metrics": tool_get_risk_metrics,
    "get_sector_exposure": tool_get_sector_exposure,
    "run_stress_test": tool_run_stress_test,
    "compare_holdings": tool_compare_holdings,
}


def execute_approved_tool(
    db: Session, tool_name: str, arguments: dict[str, Any]
) -> tuple[bool, dict[str, Any]]:
    """Validate tool name and arguments and execute strictly approved Python functions."""
    handler = APPROVED_TOOL_HANDLERS.get(tool_name)
    if handler is None:
        return False, {"error": f"Tool '{tool_name}' is not approved or registered."}

    try:
        result = handler(db, arguments or {})
        return True, result
    except (ValidationError, ValueError, LookupError) as exc:
        return False, {"error": str(exc)}
