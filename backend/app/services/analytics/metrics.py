from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Literal

import numpy as np
import pandas as pd

TRADING_DAYS_PER_YEAR = 252


@dataclass(frozen=True)
class HoldingInput:
    holding_id: int
    ticker: str
    company_name: str
    sector: str
    quantity: Decimal
    purchase_price: Decimal
    purchase_date: date


@dataclass(frozen=True)
class HoldingValuation:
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


@dataclass(frozen=True)
class PortfolioValuationResult:
    holdings: list[HoldingValuation]
    total_market_value: float
    total_invested_capital: float
    unrealized_pl: float
    total_return_pct: float
    holdings_count: int
    as_of_date: date | None
    missing_price_tickers: list[str]


@dataclass(frozen=True)
class PerformancePoint:
    snapshot_date: date
    market_value: float
    invested_value: float
    daily_return_pct: float | None
    cumulative_return_pct: float
    drawdown_pct: float


@dataclass(frozen=True)
class HistoricalPerformanceResult:
    points: list[PerformancePoint]
    start_date: date | None
    end_date: date | None
    aligned_observations: int
    total_raw_dates: int
    missing_tickers: list[str]
    latest_daily_return_pct: float | None
    period_return_pct: float | None
    methodology_note: str


@dataclass(frozen=True)
class RiskMetricsResult:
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


@dataclass(frozen=True)
class StockExposureItem:
    ticker: str
    company_name: str
    sector: str
    market_value: float
    weight_pct: float


@dataclass(frozen=True)
class SectorExposureItem:
    sector: str
    market_value: float
    weight_pct: float
    stock_count: int


@dataclass(frozen=True)
class ExposureResult:
    stock_exposures: list[StockExposureItem]
    sector_exposures: list[SectorExposureItem]
    largest_sector: SectorExposureItem | None
    largest_holding: StockExposureItem | None
    top_3_weight_pct: float
    hhi: float
    concentration_observations: list[str]


@dataclass(frozen=True)
class CorrelationResult:
    tickers: list[str]
    matrix: list[list[float | None]]
    observation_count: int
    start_date: date | None
    end_date: date | None


@dataclass(frozen=True)
class StressTestResult:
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


def compute_portfolio_valuation(
    holdings: list[HoldingInput],
    latest_prices: dict[str, tuple[date, Decimal]],
) -> PortfolioValuationResult:
    """Compute current market value, invested capital, unrealized P/L, and weights."""
    if not holdings:
        return PortfolioValuationResult(
            holdings=[],
            total_market_value=0.0,
            total_invested_capital=0.0,
            unrealized_pl=0.0,
            total_return_pct=0.0,
            holdings_count=0,
            as_of_date=None,
            missing_price_tickers=[],
        )

    raw_items: list[dict] = []
    missing_tickers: set[str] = set()
    latest_dates: list[date] = []
    total_market = 0.0
    total_invested = 0.0

    for h in holdings:
        qty = float(h.quantity)
        buy_price = float(h.purchase_price)
        invested = qty * buy_price
        price_entry = latest_prices.get(h.ticker)
        if price_entry is None or float(price_entry[1]) <= 0:
            missing_tickers.add(h.ticker)
            latest_price = None
            latest_date = None
            market_val = 0.0
            pl = -invested
            pl_pct = -100.0 if invested > 0 else 0.0
        else:
            latest_date, dec_price = price_entry
            latest_price = float(dec_price)
            latest_dates.append(latest_date)
            market_val = qty * latest_price
            pl = market_val - invested
            pl_pct = (pl / invested * 100.0) if invested > 0 else 0.0

        total_market += market_val
        total_invested += invested
        raw_items.append(
            {
                "holding_id": h.holding_id,
                "ticker": h.ticker,
                "company_name": h.company_name,
                "sector": h.sector,
                "quantity": qty,
                "purchase_price": buy_price,
                "purchase_date": h.purchase_date,
                "latest_price": latest_price,
                "latest_price_date": latest_date,
                "invested_value": round(invested, 4),
                "market_value": round(market_val, 4),
                "unrealized_pl": round(pl, 4),
                "unrealized_pl_pct": round(pl_pct, 4),
            }
        )

    valued_holdings: list[HoldingValuation] = []
    for item in raw_items:
        weight = (item["market_value"] / total_market * 100.0) if total_market > 0 else 0.0
        valued_holdings.append(
            HoldingValuation(
                holding_id=item["holding_id"],
                ticker=item["ticker"],
                company_name=item["company_name"],
                sector=item["sector"],
                quantity=item["quantity"],
                purchase_price=item["purchase_price"],
                purchase_date=item["purchase_date"],
                latest_price=item["latest_price"],
                latest_price_date=item["latest_price_date"],
                invested_value=round(item["invested_value"], 2),
                market_value=round(item["market_value"], 2),
                unrealized_pl=round(item["unrealized_pl"], 2),
                unrealized_pl_pct=round(item["unrealized_pl_pct"], 2),
                weight_pct=round(weight, 2),
            )
        )

    valued_holdings.sort(key=lambda x: x.market_value, reverse=True)
    total_pl = total_market - total_invested
    total_return_pct = (total_pl / total_invested * 100.0) if total_invested > 0 else 0.0

    return PortfolioValuationResult(
        holdings=valued_holdings,
        total_market_value=round(total_market, 2),
        total_invested_capital=round(total_invested, 2),
        unrealized_pl=round(total_pl, 2),
        total_return_pct=round(total_return_pct, 2),
        holdings_count=len(valued_holdings),
        as_of_date=max(latest_dates) if latest_dates else None,
        missing_price_tickers=sorted(missing_tickers),
    )


def compute_historical_performance(
    holdings: list[HoldingInput],
    price_matrix: pd.DataFrame,
) -> HistoricalPerformanceResult:
    """Reconstruct historical portfolio value series over aligned adjusted-close observations."""
    methodology = (
        "Simplified hypothetical historical portfolio reconstruction using current share "
        "quantities held constant across aligned adjusted-close trading days. Separated from "
        "actual purchase-date unrealized P/L."
    )
    if not holdings or price_matrix is None or price_matrix.empty:
        return HistoricalPerformanceResult(
            points=[],
            start_date=None,
            end_date=None,
            aligned_observations=0,
            total_raw_dates=0 if price_matrix is None else len(price_matrix),
            missing_tickers=sorted({h.ticker for h in holdings}),
            latest_daily_return_pct=None,
            period_return_pct=None,
            methodology_note=methodology,
        )

    qty_by_ticker: dict[str, float] = {}
    total_invested = 0.0
    for h in holdings:
        qty_by_ticker[h.ticker] = qty_by_ticker.get(h.ticker, 0.0) + float(h.quantity)
        total_invested += float(h.quantity) * float(h.purchase_price)

    held_tickers = sorted(qty_by_ticker.keys())
    missing_tickers = [t for t in held_tickers if t not in price_matrix.columns]
    available_tickers = [t for t in held_tickers if t in price_matrix.columns]

    if not available_tickers or missing_tickers:
        # Require complete alignment across all held tickers so missing tickers never distort totals
        if not available_tickers:
            return HistoricalPerformanceResult(
                points=[],
                start_date=None,
                end_date=None,
                aligned_observations=0,
                total_raw_dates=len(price_matrix),
                missing_tickers=missing_tickers,
                latest_daily_return_pct=None,
                period_return_pct=None,
                methodology_note=methodology,
            )

    sub_df = price_matrix[available_tickers].copy()
    sub_df = sub_df.sort_index()
    # Filter strictly positive numeric values and align trading days
    sub_df = sub_df.apply(pd.to_numeric, errors="coerce")
    sub_df = sub_df.where(sub_df > 0)
    total_raw_dates = len(sub_df)
    aligned_df = sub_df.dropna(how="any")

    if aligned_df.empty:
        return HistoricalPerformanceResult(
            points=[],
            start_date=None,
            end_date=None,
            aligned_observations=0,
            total_raw_dates=total_raw_dates,
            missing_tickers=missing_tickers,
            latest_daily_return_pct=None,
            period_return_pct=None,
            methodology_note=methodology,
        )

    weights_vec = pd.Series({t: qty_by_ticker[t] for t in available_tickers})
    portfolio_values = aligned_df.mul(weights_vec, axis=1).sum(axis=1)
    daily_returns = portfolio_values.pct_change()
    running_peaks = portfolio_values.cummax()
    drawdowns = (portfolio_values - running_peaks) / running_peaks

    first_val = float(portfolio_values.iloc[0])
    points: list[PerformancePoint] = []
    for idx, val in portfolio_values.items():
        snap_date = idx.date() if hasattr(idx, "date") else idx
        val_f = float(val)
        dr = daily_returns.loc[idx]
        dr_pct = round(float(dr) * 100.0, 4) if pd.notna(dr) else None
        cum_ret = ((val_f - first_val) / first_val * 100.0) if first_val > 0 else 0.0
        dd_pct = float(drawdowns.loc[idx]) * 100.0
        points.append(
            PerformancePoint(
                snapshot_date=snap_date,
                market_value=round(val_f, 2),
                invested_value=round(total_invested, 2),
                daily_return_pct=dr_pct,
                cumulative_return_pct=round(cum_ret, 2),
                drawdown_pct=round(dd_pct, 2),
            )
        )

    latest_dr = points[-1].daily_return_pct if len(points) >= 2 else None
    period_ret = points[-1].cumulative_return_pct if len(points) >= 2 else 0.0

    return HistoricalPerformanceResult(
        points=points,
        start_date=points[0].snapshot_date,
        end_date=points[-1].snapshot_date,
        aligned_observations=len(points),
        total_raw_dates=total_raw_dates,
        missing_tickers=missing_tickers,
        latest_daily_return_pct=latest_dr,
        period_return_pct=period_ret,
        methodology_note=methodology,
    )


def compute_risk_metrics(perf: HistoricalPerformanceResult) -> RiskMetricsResult:
    """Compute annualized volatility (sqrt(252)) and maximum drawdown from aligned series."""
    if not perf.points:
        return RiskMetricsResult(
            annualized_volatility_pct=None,
            max_drawdown_pct=None,
            peak_date=None,
            trough_date=None,
            best_daily_return_pct=None,
            worst_daily_return_pct=None,
            observation_start=None,
            observation_end=None,
            observation_count=0,
            annualization_trading_days=TRADING_DAYS_PER_YEAR,
            data_completeness_pct=0.0,
            missing_tickers=perf.missing_tickers,
        )

    completeness = (
        round(perf.aligned_observations / perf.total_raw_dates * 100.0, 2)
        if perf.total_raw_dates > 0
        else 100.0
    )

    returns = np.array(
        [p.daily_return_pct / 100.0 for p in perf.points if p.daily_return_pct is not None],
        dtype=float,
    )
    ann_vol: float | None = None
    best_day: float | None = None
    worst_day: float | None = None
    if len(returns) >= 2:
        ann_vol = round(float(np.std(returns, ddof=1) * np.sqrt(TRADING_DAYS_PER_YEAR) * 100.0), 2)
        best_day = round(float(np.max(returns) * 100.0), 2)
        worst_day = round(float(np.min(returns) * 100.0), 2)
    elif len(returns) == 1:
        best_day = round(float(returns[0] * 100.0), 2)
        worst_day = best_day

    # Identify peak and trough dates for maximum drawdown
    values = [p.market_value for p in perf.points]
    dates = [p.snapshot_date for p in perf.points]
    running_peak = values[0]
    running_peak_date = dates[0]
    max_dd = 0.0
    best_peak_date = dates[0]
    best_trough_date = dates[0]

    for dt, val in zip(dates, values):
        if val > running_peak:
            running_peak = val
            running_peak_date = dt
        dd = (val - running_peak) / running_peak if running_peak > 0 else 0.0
        if dd < max_dd:
            max_dd = dd
            best_peak_date = running_peak_date
            best_trough_date = dt

    return RiskMetricsResult(
        annualized_volatility_pct=ann_vol,
        max_drawdown_pct=round(max_dd * 100.0, 2),
        peak_date=best_peak_date,
        trough_date=best_trough_date,
        best_daily_return_pct=best_day,
        worst_daily_return_pct=worst_day,
        observation_start=perf.start_date,
        observation_end=perf.end_date,
        observation_count=perf.aligned_observations,
        annualization_trading_days=TRADING_DAYS_PER_YEAR,
        data_completeness_pct=completeness,
        missing_tickers=perf.missing_tickers,
    )


def compute_exposure(valuation: PortfolioValuationResult) -> ExposureResult:
    """Compute per-stock and per-sector allocation weights and concentration insights."""
    if not valuation.holdings or valuation.total_market_value <= 0:
        return ExposureResult(
            stock_exposures=[],
            sector_exposures=[],
            largest_sector=None,
            largest_holding=None,
            top_3_weight_pct=0.0,
            hhi=0.0,
            concentration_observations=["Portfolio has no active valued holdings."],
        )

    total_mv = valuation.total_market_value

    stock_map: dict[str, dict] = {}
    sector_map: dict[str, dict] = {}

    for h in valuation.holdings:
        if h.ticker not in stock_map:
            stock_map[h.ticker] = {
                "ticker": h.ticker,
                "company_name": h.company_name,
                "sector": h.sector,
                "market_value": 0.0,
            }
        stock_map[h.ticker]["market_value"] += h.market_value

        if h.sector not in sector_map:
            sector_map[h.sector] = {"sector": h.sector, "market_value": 0.0, "tickers": set()}
        sector_map[h.sector]["market_value"] += h.market_value
        sector_map[h.sector]["tickers"].add(h.ticker)

    stock_exposures = [
        StockExposureItem(
            ticker=v["ticker"],
            company_name=v["company_name"],
            sector=v["sector"],
            market_value=round(v["market_value"], 2),
            weight_pct=round(v["market_value"] / total_mv * 100.0, 2),
        )
        for v in stock_map.values()
    ]
    stock_exposures.sort(key=lambda x: x.weight_pct, reverse=True)

    sector_exposures = [
        SectorExposureItem(
            sector=v["sector"],
            market_value=round(v["market_value"], 2),
            weight_pct=round(v["market_value"] / total_mv * 100.0, 2),
            stock_count=len(v["tickers"]),
        )
        for v in sector_map.values()
    ]
    sector_exposures.sort(key=lambda x: x.weight_pct, reverse=True)

    largest_sector = sector_exposures[0] if sector_exposures else None
    largest_holding = stock_exposures[0] if stock_exposures else None
    top_3_weight = round(sum(s.weight_pct for s in stock_exposures[:3]), 2)
    hhi = round(sum((s.weight_pct / 100.0) ** 2 for s in stock_exposures), 4)

    observations: list[str] = []
    if largest_sector is not None:
        if largest_sector.weight_pct >= 50.0:
            observations.append(
                f"High sector concentration: {largest_sector.sector} accounts for {largest_sector.weight_pct:.2f}% of portfolio value."
            )
        elif largest_sector.weight_pct >= 35.0:
            observations.append(
                f"Moderate sector tilt: {largest_sector.sector} is the largest sector at {largest_sector.weight_pct:.2f}%."
            )
        else:
            observations.append(
                f"Balanced sector spread: largest sector {largest_sector.sector} represents {largest_sector.weight_pct:.2f}%."
            )

    if largest_holding is not None and largest_holding.weight_pct >= 30.0:
        observations.append(
            f"Single-stock concentration: {largest_holding.ticker} represents {largest_holding.weight_pct:.2f}% of total value."
        )

    if len(stock_exposures) >= 3:
        observations.append(
            f"Top 3 holdings account for {top_3_weight:.2f}% of total portfolio value (HHI={hhi:.3f})."
        )

    return ExposureResult(
        stock_exposures=stock_exposures,
        sector_exposures=sector_exposures,
        largest_sector=largest_sector,
        largest_holding=largest_holding,
        top_3_weight_pct=top_3_weight,
        hhi=hhi,
        concentration_observations=observations,
    )


def compute_correlation_matrix(
    price_matrix: pd.DataFrame,
    min_periods: int = 10,
) -> CorrelationResult:
    """Compute pairwise Pearson correlation of daily simple returns."""
    if price_matrix is None or price_matrix.empty:
        return CorrelationResult(
            tickers=[],
            matrix=[],
            observation_count=0,
            start_date=None,
            end_date=None,
        )

    df = price_matrix.sort_index().apply(pd.to_numeric, errors="coerce")
    df = df.where(df > 0)
    returns = df.pct_change(fill_method=None).dropna(how="all")
    tickers = list(returns.columns)
    if returns.empty or not tickers:
        return CorrelationResult(
            tickers=tickers,
            matrix=[[1.0 if i == j else None for j in range(len(tickers))] for i in range(len(tickers))],
            observation_count=0,
            start_date=None,
            end_date=None,
        )

    corr_df = returns.corr(method="pearson", min_periods=min_periods)
    matrix: list[list[float | None]] = []
    for row_t in tickers:
        row_vals: list[float | None] = []
        for col_t in tickers:
            val = corr_df.loc[row_t, col_t]
            row_vals.append(round(float(val), 4) if pd.notna(val) else None)
        matrix.append(row_vals)

    start_dt = returns.index[0].date() if hasattr(returns.index[0], "date") else returns.index[0]
    end_dt = returns.index[-1].date() if hasattr(returns.index[-1], "date") else returns.index[-1]

    return CorrelationResult(
        tickers=tickers,
        matrix=matrix,
        observation_count=len(returns),
        start_date=start_dt,
        end_date=end_dt,
    )


def compute_stress_test(
    valuation: PortfolioValuationResult,
    scenario_type: Literal["market_wide", "individual_stock"],
    decline_pct: float,
    ticker: str | None = None,
) -> StressTestResult:
    """Run a hypothetical market-wide or single-stock decline simulation."""
    if decline_pct <= 0 or decline_pct > 100:
        raise ValueError("Decline percentage must be greater than 0 and at most 100.")
    if valuation.total_market_value <= 0:
        raise ValueError("Portfolio has zero market value; add valued holdings before running stress tests.")

    disclaimer = (
        "Hypothetical scenario analysis only. Assumes linear shock propagation and does not "
        "represent a forecast or investment recommendation."
    )
    orig_val = valuation.total_market_value

    if scenario_type == "market_wide":
        est_loss = round(orig_val * (decline_pct / 100.0), 2)
        revised_val = round(max(orig_val - est_loss, 0.0), 2)
        pct_change = round(-decline_pct, 2)
        return StressTestResult(
            is_hypothetical=True,
            scenario_type="market_wide",
            decline_pct=round(decline_pct, 2),
            affected_ticker=None,
            original_portfolio_value=orig_val,
            estimated_loss=est_loss,
            revised_portfolio_value=revised_val,
            portfolio_change_pct=pct_change,
            affected_holding_value=None,
            disclaimer=disclaimer,
        )

    if not ticker or not ticker.strip():
        raise ValueError("A stock ticker is required for individual_stock stress tests.")

    norm_ticker = ticker.strip().upper()
    holding_value = sum(h.market_value for h in valuation.holdings if h.ticker == norm_ticker)
    if holding_value <= 0:
        raise ValueError(f"Ticker {norm_ticker} is not an active valued holding in this portfolio.")

    est_loss = round(holding_value * (decline_pct / 100.0), 2)
    revised_val = round(max(orig_val - est_loss, 0.0), 2)
    pct_change = round(-(est_loss / orig_val * 100.0), 2) if orig_val > 0 else 0.0

    return StressTestResult(
        is_hypothetical=True,
        scenario_type="individual_stock",
        decline_pct=round(decline_pct, 2),
        affected_ticker=norm_ticker,
        original_portfolio_value=orig_val,
        estimated_loss=est_loss,
        revised_portfolio_value=revised_val,
        portfolio_change_pct=pct_change,
        affected_holding_value=round(holding_value, 2),
        disclaimer=disclaimer,
    )
