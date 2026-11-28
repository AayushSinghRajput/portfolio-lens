"use client";

import { ArrowUpRight, Download } from "lucide-react";
import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { PerformanceChartPanel } from "@/components/dashboard/OverviewCharts";
import { EmptyState, ErrorBanner, PanelSkeleton } from "@/components/ui/StateBlocks";
import {
  formatCurrency,
  formatPercent,
  formatShares,
  formatShortDate,
  formatSignedCurrency,
} from "@/lib/format";
import { api, apiCache } from "@/services/api";
import type {
  ExposureData,
  HoldingItem,
  PortfolioPerformance,
  PortfolioSummary,
} from "@/types/api";

export default function OverviewPage() {
  const [summary, setSummary] = useState<PortfolioSummary | null>(() =>
    apiCache.getSummary()
  );
  const [performance, setPerformance] = useState<PortfolioPerformance | null>(
    () => apiCache.getPerformance()
  );
  const [exposure, setExposure] = useState<ExposureData | null>(() =>
    apiCache.getExposure()
  );
  const [holdings, setHoldings] = useState<HoldingItem[]>(
    () => apiCache.getHoldings() ?? []
  );
  const [loading, setLoading] = useState(() => !apiCache.getSummary());
  const [error, setError] = useState<string | null>(null);

  const [reloadTick, setReloadTick] = useState(0);

  const loadDashboard = useCallback(() => {
    setLoading(true);
    setError(null);
    setReloadTick((n) => n + 1);
  }, []);

  useEffect(() => {
    let active = true;
    const force = reloadTick > 0;
    Promise.all([
      api.getPortfolioSummary(force),
      api.getPortfolioPerformance(force),
      api.getExposure(force),
      api.getHoldings(force),
    ])
      .then(([sumRes, perfRes, expRes, holdRes]) => {
        if (!active) return;
        setSummary(sumRes);
        setPerformance(perfRes);
        setExposure(expRes);
        setHoldings(holdRes);
        setError(null);
        api.prefetchAllTabs();
      })
      .catch((err) => {
        if (!active) return;
        setError(
          err instanceof Error
            ? err.message
            : "Unable to load portfolio overview from backend."
        );
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [reloadTick]);

  if (loading) {
    return (
      <div className="space-y-5">
        <PanelSkeleton heightClass="h-24" label="Loading portfolio KPIs" />
        <div className="grid grid-cols-1 xl:grid-cols-3 gap-5">
          <div className="xl:col-span-2">
            <PanelSkeleton heightClass="h-96" label="Loading performance chart" />
          </div>
          <PanelSkeleton heightClass="h-96" label="Loading sector allocation" />
        </div>
      </div>
    );
  }

  if (error) {
    return <ErrorBanner message={error} onRetry={loadDashboard} />;
  }

  if (!summary || holdings.length === 0) {
    return (
      <EmptyState
        title="No portfolio holdings configured"
        description="Add equity positions from the curated 10-stock US universe to compute historical performance, volatility, and stress scenarios."
        action={
          <Link
            href="/holdings"
            className="inline-flex items-center gap-1.5 rounded-md bg-teal-600 px-3.5 py-2 text-xs font-medium text-white hover:bg-teal-500"
          >
            Configure Holdings
          </Link>
        }
      />
    );
  }

  const plPositive = summary.unrealized_pl >= 0;
  const dailyPositive = (summary.latest_daily_return_pct ?? 0) >= 0;

  return (
    <div className="space-y-5">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
        <div>
          <h1 className="text-lg font-semibold tracking-tight text-slate-100">
            Portfolio Overview
          </h1>
          <p className="text-xs text-slate-400">
            Illustrative sample portfolio · Valuation as of{" "}
            <span className="font-numeric text-slate-300">
              {formatShortDate(summary.as_of_date)}
            </span>{" "}
            (Yahoo Finance adjusted close)
          </p>
        </div>
        <div className="flex items-center gap-2">
          <a
            href={api.getExportCsvUrl()}
            className="inline-flex items-center gap-1.5 rounded-md border border-[#2B3B55] bg-[#0F1522] px-3 py-1.5 text-xs font-medium text-slate-200 hover:bg-[#141C2B] focus-visible:outline-2 focus-visible:outline-teal-400 transition-colors"
          >
            <Download className="h-3.5 w-3.5 text-slate-400" aria-hidden="true" />
            Export CSV
          </a>
          <Link
            href="/holdings"
            className="inline-flex items-center gap-1 rounded-md bg-teal-600 px-3 py-1.5 text-xs font-medium text-white hover:bg-teal-500 focus-visible:outline-2 focus-visible:outline-teal-400 transition-colors"
          >
            Manage Holdings
            <ArrowUpRight className="h-3.5 w-3.5" aria-hidden="true" />
          </Link>
        </div>
      </div>

      {/* Institutional KPI Ledger Bar */}
      <section
        aria-label="Key Portfolio Metrics"
        className="rounded-md border border-[#1E293B] bg-[#0F1522] grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 divide-y sm:divide-y-0 sm:divide-x divide-[#1E293B]"
      >
        <div className="p-4">
          <p className="text-[11px] font-medium uppercase tracking-wider text-slate-400">
            Market Value
          </p>
          <p className="font-numeric text-xl font-semibold text-slate-100 mt-1">
            {formatCurrency(summary.total_market_value)}
          </p>
          <p className="font-numeric text-[11px] text-slate-400 mt-1">
            {summary.holdings_count} active holdings
          </p>
        </div>

        <div className="p-4">
          <p className="text-[11px] font-medium uppercase tracking-wider text-slate-400">
            Invested Capital
          </p>
          <p className="font-numeric text-xl font-semibold text-slate-100 mt-1">
            {formatCurrency(summary.total_invested_capital)}
          </p>
          <p className="text-[11px] text-slate-400 mt-1">Cost basis (USD)</p>
        </div>

        <div className="p-4">
          <p className="text-[11px] font-medium uppercase tracking-wider text-slate-400">
            Unrealized P/L
          </p>
          <p
            className={`font-numeric text-xl font-semibold mt-1 ${
              plPositive ? "text-emerald-400" : "text-red-400"
            }`}
          >
            {formatSignedCurrency(summary.unrealized_pl)}
          </p>
          <p
            className={`font-numeric text-[11px] mt-1 ${
              plPositive ? "text-emerald-400/80" : "text-red-400/80"
            }`}
          >
            {formatPercent(summary.total_return_pct, true)} total return
          </p>
        </div>

        <div className="p-4">
          <p className="text-[11px] font-medium uppercase tracking-wider text-slate-400">
            Latest Daily Move
          </p>
          <p
            className={`font-numeric text-xl font-semibold mt-1 ${
              dailyPositive ? "text-emerald-400" : "text-red-400"
            }`}
          >
            {formatPercent(summary.latest_daily_return_pct, true)}
          </p>
          <p className="text-[11px] text-slate-400 mt-1">1-day portfolio return</p>
        </div>

        <div className="p-4">
          <p className="text-[11px] font-medium uppercase tracking-wider text-slate-400">
            1Y Risk Profile
          </p>
          <div className="mt-1 flex items-baseline gap-2">
            <span className="font-numeric text-lg font-semibold text-slate-100">
              {formatPercent(summary.annualized_volatility_pct)}
            </span>
            <span className="text-[11px] text-slate-400">vol</span>
          </div>
          <p className="font-numeric text-[11px] text-red-400/90 mt-1">
            Max DD {formatPercent(summary.max_drawdown_pct)}
          </p>
        </div>
      </section>

      {/* Main Chart + Allocation Breakdown */}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-5">
        <div className="xl:col-span-2">
          {performance && <PerformanceChartPanel performance={performance} />}
        </div>

        <section
          aria-label="Sector Allocation and Concentration"
          className="rounded-md border border-[#1E293B] bg-[#0F1522] flex flex-col justify-between"
        >
          <div>
            <div className="flex items-center justify-between px-5 py-3.5 border-b border-[#1E293B]">
              <div>
                <h2 className="text-sm font-semibold tracking-tight text-slate-100">
                  Sector Exposure
                </h2>
                <p className="text-[11px] text-slate-400 mt-0.5">
                  Portfolio weight by GICS sector
                </p>
              </div>
              <Link
                href="/analytics"
                className="text-[11px] font-medium text-teal-400 hover:text-teal-300"
              >
                Risk Matrix →
              </Link>
            </div>

            <div className="p-5 space-y-3.5">
              {exposure?.sector_exposures.map((sec) => (
                <div key={sec.sector} className="space-y-1.5">
                  <div className="flex items-center justify-between text-xs">
                    <span className="text-slate-200 font-medium">{sec.sector}</span>
                    <span className="font-numeric text-slate-300">
                      {sec.weight_pct.toFixed(2)}%{" "}
                      <span className="text-slate-500">
                        ({formatCurrency(sec.market_value)})
                      </span>
                    </span>
                  </div>
                  <div className="h-1.5 w-full rounded-sm bg-[#1A2436] overflow-hidden">
                    <div
                      className="h-full bg-teal-500/80 rounded-sm"
                      style={{ width: `${Math.min(sec.weight_pct, 100)}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>

          {exposure && (
            <div className="border-t border-[#1E293B] bg-[#0B101B]/60 p-4 space-y-2">
              <div className="flex items-center justify-between text-xs">
                <span className="text-slate-400">Top Holding</span>
                <span className="font-numeric font-medium text-slate-200">
                  {exposure.largest_holding?.ticker} (
                  {exposure.largest_holding?.weight_pct.toFixed(2)}%)
                </span>
              </div>
              <div className="flex items-center justify-between text-xs">
                <span className="text-slate-400">Top 3 Concentration</span>
                <span className="font-numeric font-medium text-slate-200">
                  {exposure.top_3_weight_pct.toFixed(2)}%
                </span>
              </div>
              {exposure.concentration_observations[0] && (
                <p className="text-[11px] text-slate-400 pt-1 leading-relaxed">
                  {exposure.concentration_observations[0]}
                </p>
              )}
            </div>
          )}
        </section>
      </div>

      {/* Holdings Summary Table */}
      <section
        aria-label="Holdings Breakdown"
        className="rounded-md border border-[#1E293B] bg-[#0F1522]"
      >
        <div className="flex items-center justify-between px-5 py-3.5 border-b border-[#1E293B]">
          <div>
            <h2 className="text-sm font-semibold tracking-tight text-slate-100">
              Holdings Position Ledger
            </h2>
            <p className="text-[11px] text-slate-400 mt-0.5">
              Sorted by current market value
            </p>
          </div>
          <Link
            href="/holdings"
            className="text-xs font-medium text-teal-400 hover:text-teal-300"
          >
            Add / Edit Positions →
          </Link>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-[#141C2B] text-slate-400 border-b border-[#1E293B]">
              <tr>
                <th className="py-2.5 px-4 font-medium">Ticker</th>
                <th className="py-2.5 px-4 font-medium">Company</th>
                <th className="py-2.5 px-4 font-medium">Sector</th>
                <th className="py-2.5 px-4 font-medium text-right">Shares</th>
                <th className="py-2.5 px-4 font-medium text-right">Avg Cost</th>
                <th className="py-2.5 px-4 font-medium text-right">Latest</th>
                <th className="py-2.5 px-4 font-medium text-right">Market Value</th>
                <th className="py-2.5 px-4 font-medium text-right">Unrealized P/L</th>
                <th className="py-2.5 px-4 font-medium text-right">Weight</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#1E293B]">
              {holdings.map((h) => {
                const pos = h.unrealized_pl >= 0;
                return (
                  <tr key={h.holding_id} className="hover:bg-[#141C2B]/70 transition-colors">
                    <td className="py-2.5 px-4 font-numeric font-semibold text-teal-300">
                      {h.ticker}
                    </td>
                    <td className="py-2.5 px-4 text-slate-200">{h.company_name}</td>
                    <td className="py-2.5 px-4 text-slate-400">{h.sector}</td>
                    <td className="py-2.5 px-4 text-right font-numeric text-slate-200">
                      {formatShares(h.quantity)}
                    </td>
                    <td className="py-2.5 px-4 text-right font-numeric text-slate-300">
                      {formatCurrency(h.purchase_price)}
                    </td>
                    <td className="py-2.5 px-4 text-right font-numeric text-slate-200">
                      {formatCurrency(h.latest_price)}
                    </td>
                    <td className="py-2.5 px-4 text-right font-numeric font-medium text-slate-100">
                      {formatCurrency(h.market_value)}
                    </td>
                    <td
                      className={`py-2.5 px-4 text-right font-numeric font-medium ${
                        pos ? "text-emerald-400" : "text-red-400"
                      }`}
                    >
                      {formatSignedCurrency(h.unrealized_pl)} ({formatPercent(h.unrealized_pl_pct, true)})
                    </td>
                    <td className="py-2.5 px-4 text-right font-numeric text-slate-200">
                      {h.weight_pct.toFixed(2)}%
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
