from datetime import date
from decimal import Decimal

import numpy as np
import pandas as pd
import pytest

from app.services.analytics.metrics import (
    HoldingInput,
    compute_correlation_matrix,
    compute_exposure,
    compute_historical_performance,
    compute_portfolio_valuation,
    compute_risk_metrics,
    compute_stress_test,
)


def _sample_holdings() -> list[HoldingInput]:
    return [
        HoldingInput(
            holding_id=1,
            ticker="AAPL",
            company_name="Apple Inc.",
            sector="Technology",
            quantity=Decimal("10"),
            purchase_price=Decimal("100.00"),
            purchase_date=date(2026, 1, 2),
        ),
        HoldingInput(
            holding_id=2,
            ticker="JPM",
            company_name="JPMorgan Chase & Co.",
            sector="Financials",
            quantity=Decimal("5"),
            purchase_price=Decimal("200.00"),
            purchase_date=date(2026, 1, 2),
        ),
    ]


def test_portfolio_valuation_and_exposure() -> None:
    holdings = _sample_holdings()
    latest = {
        "AAPL": (date(2026, 1, 10), Decimal("120.00")),
        "JPM": (date(2026, 1, 10), Decimal("220.00")),
    }
    val = compute_portfolio_valuation(holdings, latest)
    # AAPL: 10*120=1200 (invested 1000), JPM: 5*220=1100 (invested 1000)
    assert val.total_market_value == 2300.00
    assert val.total_invested_capital == 2000.00
    assert val.unrealized_pl == 300.00
    assert val.total_return_pct == 15.00
    assert val.holdings_count == 2
    assert val.as_of_date == date(2026, 1, 10)
    assert val.missing_price_tickers == []

    exp = compute_exposure(val)
    assert exp.largest_holding is not None
    assert exp.largest_holding.ticker == "AAPL"
    assert exp.largest_holding.weight_pct == pytest.approx(52.17, abs=0.01)
    assert exp.largest_sector is not None
    assert exp.largest_sector.sector == "Technology"
    assert exp.sector_exposures[1].sector == "Financials"


def test_empty_portfolio_and_zero_invested_guards() -> None:
    val = compute_portfolio_valuation([], {})
    assert val.total_market_value == 0.0
    assert val.total_invested_capital == 0.0
    assert val.unrealized_pl == 0.0
    assert val.total_return_pct == 0.0
    assert val.holdings_count == 0

    zero_cost = [
        HoldingInput(
            holding_id=1,
            ticker="AAPL",
            company_name="Apple Inc.",
            sector="Technology",
            quantity=Decimal("10"),
            purchase_price=Decimal("0"),
            purchase_date=date(2026, 1, 2),
        )
    ]
    val_zero = compute_portfolio_valuation(zero_cost, {"AAPL": (date(2026, 1, 5), Decimal("100"))})
    assert val_zero.total_return_pct == 0.0


def test_historical_performance_volatility_and_max_drawdown() -> None:
    holdings = [
        HoldingInput(
            holding_id=1,
            ticker="AAPL",
            company_name="Apple Inc.",
            sector="Technology",
            quantity=Decimal("10"),
            purchase_price=Decimal("100.00"),
            purchase_date=date(2026, 1, 2),
        )
    ]
    # Values: 1000 -> 1200 (+20%) -> 900 (-25% from peak 1200) -> 990 (+10%)
    idx = pd.to_datetime(["2026-01-02", "2026-01-05", "2026-01-06", "2026-01-07", "2026-01-08"])
    df = pd.DataFrame({"AAPL": [100.0, 120.0, float("nan"), 90.0, 99.0]}, index=idx)

    perf = compute_historical_performance(holdings, df)
    assert perf.aligned_observations == 4
    assert perf.total_raw_dates == 5
    assert perf.latest_daily_return_pct == pytest.approx(10.0, abs=0.01)
    assert perf.period_return_pct == pytest.approx(-1.0, abs=0.01)

    risk = compute_risk_metrics(perf)
    expected_returns = np.array([0.20, -0.25, 0.10])
    expected_vol = round(float(np.std(expected_returns, ddof=1) * np.sqrt(252) * 100.0), 2)
    assert risk.annualized_volatility_pct == expected_vol
    assert risk.max_drawdown_pct == -25.00
    assert risk.peak_date == date(2026, 1, 5)
    assert risk.trough_date == date(2026, 1, 7)
    assert risk.data_completeness_pct == 80.0


def test_correlation_matrix_known_series() -> None:
    idx = pd.date_range("2026-01-01", periods=5, freq="B")
    # Perfectly negatively correlated daily returns between A and B
    df = pd.DataFrame(
        {
            "A": [100.0, 110.0, 100.0, 110.0, 100.0],
            "B": [100.0, 90.0, 100.0, 90.0, 100.0],
        },
        index=idx,
    )
    corr = compute_correlation_matrix(df, min_periods=2)
    assert corr.tickers == ["A", "B"]
    assert corr.matrix[0][0] == 1.0
    assert corr.matrix[0][1] < -0.95


def test_stress_testing_market_and_single_stock() -> None:
    holdings = _sample_holdings()
    latest = {
        "AAPL": (date(2026, 1, 10), Decimal("120.00")),
        "JPM": (date(2026, 1, 10), Decimal("220.00")),
    }
    val = compute_portfolio_valuation(holdings, latest)

    mkt = compute_stress_test(val, "market_wide", 10.0)
    assert mkt.is_hypothetical is True
    assert mkt.original_portfolio_value == 2300.00
    assert mkt.estimated_loss == 230.00
    assert mkt.revised_portfolio_value == 2070.00
    assert mkt.portfolio_change_pct == -10.00

    single = compute_stress_test(val, "individual_stock", 20.0, ticker="aapl")
    assert single.affected_ticker == "AAPL"
    assert single.affected_holding_value == 1200.00
    assert single.estimated_loss == 240.00
    assert single.revised_portfolio_value == 2060.00
    assert single.portfolio_change_pct == pytest.approx(-10.43, abs=0.01)

    with pytest.raises(ValueError, match="Decline percentage"):
        compute_stress_test(val, "market_wide", 0.0)

    with pytest.raises(ValueError, match="not an active valued holding"):
        compute_stress_test(val, "individual_stock", 10.0, ticker="NVDA")
