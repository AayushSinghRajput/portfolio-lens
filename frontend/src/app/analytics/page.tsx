"use client";

import { useCallback, useEffect, useState } from "react";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { EmptyState, ErrorBanner, PanelSkeleton } from "@/components/ui/StateBlocks";
import { formatCurrency, formatPercent, formatShortDate } from "@/lib/format";
import { api, apiCache } from "@/services/api";
import type {
  CorrelationData,
  ExposureData,
  PortfolioPerformance,
  RiskMetrics,
} from "@/types/api";

function getCorrelationCellStyle(val: number | null, isDiagonal: boolean): string {
  if (val === null) return "bg-[#090D16] text-slate-500";
  if (isDiagonal) return "bg-[#141C2B] text-slate-300";
  if (val >= 0.65) return "bg-teal-900/60 text-teal-200";
  if (val >= 0.3) return "bg-teal-950/60 text-teal-300";
  if (val > -0.15) return "bg-[#111824] text-slate-300";
  if (val > -0.45) return "bg-red-950/40 text-red-300";
  return "bg-red-900/60 text-red-200";
}

export default function AnalyticsPage() {
  const [risk, setRisk] = useState<RiskMetrics | null>(() => apiCache.getRisk());
  const [exposure, setExposure] = useState<ExposureData | null>(() =>
    apiCache.getExposure()
  );
  const [performance, setPerformance] = useState<PortfolioPerformance | null>(
    () => apiCache.getPerformance()
  );
  const [correlation, setCorrelation] = useState<CorrelationData | null>(() =>
    apiCache.getCorrelation(false)
  );
  const [includeUniverse, setIncludeUniverse] = useState(false);
  const [loading, setLoading] = useState(
    () =>
      !(
        apiCache.getRisk() &&
        apiCache.getExposure() &&
        apiCache.getPerformance() &&
        apiCache.getCorrelation(false)
      )
  );
  const [corrLoading, setCorrLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [reloadTick, setReloadTick] = useState(0);

  const loadAnalytics = useCallback(() => {
    setLoading(true);
    setError(null);
    setReloadTick((n) => n + 1);
  }, []);

  useEffect(() => {
    let active = true;
    const force = reloadTick > 0;
    Promise.all([
      api.getRiskMetrics(force),
      api.getExposure(force),
      api.getPortfolioPerformance(force),
      api.getCorrelation(false, force),
    ])
      .then(([riskRes, expRes, perfRes, corrRes]) => {
        if (!active) return;
        setRisk(riskRes);
        setExposure(expRes);
        setPerformance(perfRes);
        setCorrelation(corrRes);
        setError(null);
      })
      .catch((err) => {
        if (!active) return;
        setError(
          err instanceof Error ? err.message : "Failed to load risk analytics."
        );
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [reloadTick]);

  const toggleUniverseCorrelation = async (universeFlag: boolean) => {
    setIncludeUniverse(universeFlag);
    setCorrLoading(true);
    try {
      const corrRes = await api.getCorrelation(universeFlag);
      setCorrelation(corrRes);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load correlation matrix.");
    } finally {
      setCorrLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="space-y-5">
        <PanelSkeleton heightClass="h-24" label="Loading risk summary" />
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
          <PanelSkeleton heightClass="h-80" label="Loading drawdown chart" />
          <PanelSkeleton heightClass="h-80" label="Loading exposure chart" />
        </div>
      </div>
    );
  }

  if (error) {
    return <ErrorBanner message={error} onRetry={loadAnalytics} />;
  }

  if (!risk || !exposure || risk.observation_count === 0) {
    return (
      <EmptyState
        title="Insufficient risk observations"
        description="Ensure holdings exist and historical market data has been collected into Neon PostgreSQL."
      />
    );
  }

  const drawdownData =
    performance?.points.map((pt) => ({
      date: pt.snapshot_date,
      drawdownPct: pt.drawdown_pct,
    })) || [];

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-lg font-semibold tracking-tight text-slate-100">
          Risk & Diversification Analytics
        </h1>
        <p className="text-xs text-slate-400">
          Computed in Python (NumPy/Pandas) from {risk.observation_count} aligned trading days (
          <span className="font-numeric text-slate-300">
            {formatShortDate(risk.observation_start)}
          </span>{" "}
          to{" "}
          <span className="font-numeric text-slate-300">
            {formatShortDate(risk.observation_end)}
          </span>
          )
        </p>
      </div>

      {/* Risk KPI Ledger */}
      <section className="rounded-md border border-[#1E293B] bg-[#0F1522] grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 divide-y sm:divide-y-0 sm:divide-x divide-[#1E293B]">
        <div className="p-4">
          <p className="text-[11px] uppercase tracking-wider text-slate-400">
            Annualized Volatility
          </p>
          <p className="font-numeric text-xl font-semibold text-slate-100 mt-1">
            {formatPercent(risk.annualized_volatility_pct)}
          </p>
          <p className="text-[11px] text-slate-400 mt-1">
            Daily std × √{risk.annualization_trading_days}
          </p>
        </div>

        <div className="p-4">
          <p className="text-[11px] uppercase tracking-wider text-slate-400">
            Maximum Drawdown
          </p>
          <p className="font-numeric text-xl font-semibold text-red-400 mt-1">
            {formatPercent(risk.max_drawdown_pct)}
          </p>
          <p className="font-numeric text-[11px] text-slate-400 mt-1">
            {formatShortDate(risk.peak_date)} → {formatShortDate(risk.trough_date)}
          </p>
        </div>

        <div className="p-4">
          <p className="text-[11px] uppercase tracking-wider text-slate-400">
            Daily Return Range
          </p>
          <div className="mt-1 flex items-baseline gap-3">
            <span className="font-numeric text-base font-semibold text-emerald-400">
              {formatPercent(risk.best_daily_return_pct, true)}
            </span>
            <span className="text-slate-600">/</span>
            <span className="font-numeric text-base font-semibold text-red-400">
              {formatPercent(risk.worst_daily_return_pct, true)}
            </span>
          </div>
          <p className="text-[11px] text-slate-400 mt-1">Best / Worst session</p>
        </div>

        <div className="p-4">
          <p className="text-[11px] uppercase tracking-wider text-slate-400">
            Data Completeness
          </p>
          <p className="font-numeric text-xl font-semibold text-teal-300 mt-1">
            {risk.data_completeness_pct.toFixed(1)}%
          </p>
          <p className="font-numeric text-[11px] text-slate-400 mt-1">
            {risk.observation_count} aligned trading days
          </p>
        </div>
      </section>

      {/* Drawdown Curve & Sector Allocation */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <section className="rounded-md border border-[#1E293B] bg-[#0F1522] p-5">
          <h2 className="text-sm font-semibold tracking-tight text-slate-100">
            Historical Drawdown Profile
          </h2>
          <p className="text-[11px] text-slate-400 mt-0.5 mb-4">
            Percentage decline from running historical peak value
          </p>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={drawdownData} margin={{ top: 6, right: 8, left: 0, bottom: 0 }}>
                <defs>
                  <linearGradient id="ddFill" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#F87171" stopOpacity={0.25} />
                    <stop offset="100%" stopColor="#F87171" stopOpacity={0.02} />
                  </linearGradient>
                </defs>
                <CartesianGrid stroke="#1E293B" strokeDasharray="3 3" vertical={false} />
                <XAxis
                  dataKey="date"
                  tick={{ fill: "#64748B", fontSize: 11 }}
                  tickLine={false}
                  axisLine={{ stroke: "#1E293B" }}
                  minTickGap={40}
                  tickFormatter={(v: string) => v.slice(5)}
                />
                <YAxis
                  tick={{ fill: "#64748B", fontSize: 11 }}
                  tickLine={false}
                  axisLine={false}
                  width={52}
                  tickFormatter={(v: number) => `${v.toFixed(0)}%`}
                />
                <Tooltip
                  contentStyle={{
                    backgroundColor: "#0B101B",
                    borderColor: "#2B3B55",
                    borderRadius: "6px",
                    fontSize: "12px",
                  }}
                  formatter={(v) => [`${Number(v).toFixed(2)}%`, "Drawdown"]}
                />
                <Area
                  type="monotone"
                  dataKey="drawdownPct"
                  stroke="#F87171"
                  strokeWidth={1.6}
                  fill="url(#ddFill)"
                  dot={false}
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </section>

        <section className="rounded-md border border-[#1E293B] bg-[#0F1522] p-5">
          <h2 className="text-sm font-semibold tracking-tight text-slate-100">
            Sector Weight Distribution
          </h2>
          <p className="text-[11px] text-slate-400 mt-0.5 mb-4">
            Concentration observations: Top 3 positions ={" "}
            <span className="font-numeric text-slate-200">
              {exposure.top_3_weight_pct.toFixed(2)}%
            </span>{" "}
            · HHI = <span className="font-numeric text-slate-200">{exposure.hhi.toFixed(3)}</span>
          </p>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={exposure.sector_exposures}
                layout="vertical"
                margin={{ top: 4, right: 20, left: 10, bottom: 0 }}
              >
                <CartesianGrid stroke="#1E293B" strokeDasharray="3 3" horizontal={false} />
                <XAxis
                  type="number"
                  domain={[0, 100]}
                  tick={{ fill: "#64748B", fontSize: 11 }}
                  tickFormatter={(v: number) => `${v}%`}
                />
                <YAxis
                  type="category"
                  dataKey="sector"
                  width={130}
                  tick={{ fill: "#CBD5E1", fontSize: 11 }}
                  tickLine={false}
                />
                <Tooltip
                  contentStyle={{
                    backgroundColor: "#0B101B",
                    borderColor: "#2B3B55",
                    borderRadius: "6px",
                    fontSize: "12px",
                  }}
                  formatter={(v) => [`${Number(v).toFixed(2)}%`, "Weight"]}
                />
                <Bar dataKey="weight_pct" fill="#14B8A6" radius={[0, 3, 3, 0]} barSize={18} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>
      </div>

      {/* Individual Stock Exposure + Concentration Notes */}
      <section className="rounded-md border border-[#1E293B] bg-[#0F1522] p-5 space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <div>
            <h2 className="text-sm font-semibold tracking-tight text-slate-100">
              Individual Stock Exposure
            </h2>
            <p className="text-[11px] text-slate-400">
              Position weights aggregated by ticker
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            {exposure.concentration_observations.map((obs, idx) => (
              <span
                key={idx}
                className="rounded-sm border border-[#2B3B55] bg-[#090D16] px-2.5 py-1 text-[11px] text-slate-300"
              >
                {obs}
              </span>
            ))}
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-[#141C2B] text-slate-400 border-b border-[#1E293B]">
              <tr>
                <th className="py-2 px-3 font-medium">Ticker</th>
                <th className="py-2 px-3 font-medium">Company</th>
                <th className="py-2 px-3 font-medium">Sector</th>
                <th className="py-2 px-3 font-medium text-right">Market Value</th>
                <th className="py-2 px-3 font-medium text-right">Weight (%)</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#1E293B]">
              {exposure.stock_exposures.map((s) => (
                <tr key={s.ticker} className="hover:bg-[#141C2B]/60">
                  <td className="py-2 px-3 font-numeric font-semibold text-teal-300">
                    {s.ticker}
                  </td>
                  <td className="py-2 px-3 text-slate-200">{s.company_name}</td>
                  <td className="py-2 px-3 text-slate-400">{s.sector}</td>
                  <td className="py-2 px-3 text-right font-numeric text-slate-200">
                    {formatCurrency(s.market_value)}
                  </td>
                  <td className="py-2 px-3 text-right font-numeric font-medium text-slate-100">
                    {s.weight_pct.toFixed(2)}%
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {/* Pairwise Return Correlation Matrix */}
      <section className="rounded-md border border-[#1E293B] bg-[#0F1522] p-5 space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h2 className="text-sm font-semibold tracking-tight text-slate-100">
              Pairwise Daily Return Correlation Matrix
            </h2>
            <p className="text-[11px] text-slate-400 mt-0.5">
              Pearson correlation of daily adjusted-close returns ({correlation?.observation_count || 0}{" "}
              sessions) · Values range from -1.00 (inverse) to +1.00 (co-moving)
            </p>
          </div>

          <div
            role="tablist"
            aria-label="Correlation scope"
            className="inline-flex rounded-md border border-[#1E293B] bg-[#090D16] p-0.5 self-start sm:self-auto"
          >
            <button
              type="button"
              role="tab"
              aria-selected={!includeUniverse}
              onClick={() => void toggleUniverseCorrelation(false)}
              className={`px-2.5 py-1 text-[11px] font-medium rounded-sm cursor-pointer ${
                !includeUniverse
                  ? "bg-[#141C2B] text-teal-300"
                  : "text-slate-400 hover:text-slate-200"
              }`}
            >
              Portfolio Holdings
            </button>
            <button
              type="button"
              role="tab"
              aria-selected={includeUniverse}
              onClick={() => void toggleUniverseCorrelation(true)}
              className={`px-2.5 py-1 text-[11px] font-medium rounded-sm cursor-pointer ${
                includeUniverse
                  ? "bg-[#141C2B] text-teal-300"
                  : "text-slate-400 hover:text-slate-200"
              }`}
            >
              10-Stock Universe
            </button>
          </div>
        </div>

        {corrLoading ? (
          <div className="py-8 text-center text-xs text-slate-400">
            Calculating correlation matrix...
          </div>
        ) : correlation && correlation.tickers.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full border-collapse text-xs">
              <thead>
                <tr>
                  <th className="p-2 text-left text-slate-400 font-medium border border-[#1E293B] bg-[#141C2B]">
                    Ticker
                  </th>
                  {correlation.tickers.map((t) => (
                    <th
                      key={t}
                      className="p-2 text-center font-numeric font-semibold text-slate-200 border border-[#1E293B] bg-[#141C2B]"
                    >
                      {t}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {correlation.tickers.map((rowTicker, i) => (
                  <tr key={rowTicker}>
                    <th className="p-2 text-left font-numeric font-semibold text-slate-200 border border-[#1E293B] bg-[#141C2B]">
                      {rowTicker}
                    </th>
                    {correlation.matrix[i].map((val, j) => (
                      <td
                        key={`${rowTicker}-${correlation.tickers[j]}`}
                        className={`p-2 text-center font-numeric border border-[#1E293B] ${getCorrelationCellStyle(
                          val,
                          i === j
                        )}`}
                      >
                        {val !== null ? val.toFixed(2) : "—"}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="text-xs text-slate-400">Insufficient data to compute correlation matrix.</p>
        )}
      </section>

      {/* Contextual Metric Definitions */}
      <section className="rounded-md border border-[#1E293B] bg-[#0B101B] p-5">
        <h2 className="text-xs font-semibold uppercase tracking-wider text-slate-300 mb-3">
          Methodology & Metric Definitions
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs text-slate-400 leading-relaxed">
          <div>
            <p className="font-medium text-slate-200 mb-1">Annualized Volatility</p>
            <p>
              Measures historical daily return dispersion scaled by √252 trading days per year. Higher volatility indicates wider day-to-day portfolio swings.
            </p>
          </div>
          <div>
            <p className="font-medium text-slate-200 mb-1">Maximum Drawdown</p>
            <p>
              Captures the steepest peak-to-trough percentage loss observed within the collected 1-year window, highlighting downside stress exposure.
            </p>
          </div>
          <div>
            <p className="font-medium text-slate-200 mb-1">Pairwise Correlation & HHI</p>
            <p>
              Lower correlation pairs (+0.20 or lower) dampen combined portfolio swings. HHI closer to 1.0 signals concentrated exposure; lower values indicate broader diversification.
            </p>
          </div>
        </div>
      </section>
    </div>
  );
}
