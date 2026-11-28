"use client";

import { AlertCircle, ShieldAlert } from "lucide-react";
import { useCallback, useEffect, useState, type FormEvent } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { EmptyState, ErrorBanner, PanelSkeleton } from "@/components/ui/StateBlocks";
import { formatCurrency, formatPercent, formatSignedCurrency } from "@/lib/format";
import { api, apiCache } from "@/services/api";
import type { HoldingItem, StressTestResult } from "@/types/api";

const PRESETS = [5, 10, 20];

export default function SimulatorPage() {
  const cachedHoldings = apiCache.getHoldings();
  const [holdings, setHoldings] = useState<HoldingItem[]>(
    () => cachedHoldings ?? []
  );
  const [scenarioType, setScenarioType] = useState<"market_wide" | "individual_stock">(
    "market_wide"
  );
  const [selectedTicker, setSelectedTicker] = useState<string>(
    () => cachedHoldings?.[0]?.ticker ?? ""
  );
  const [declinePct, setDeclinePct] = useState<string>("10");
  const [result, setResult] = useState<StressTestResult | null>(null);
  const [loading, setLoading] = useState(() => !cachedHoldings);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const uniqueTickers = Array.from(new Set(holdings.map((h) => h.ticker)));

  const executeSimulation = useCallback(
    async (
      mode: "market_wide" | "individual_stock",
      pct: number,
      ticker?: string
    ) => {
      setRunning(true);
      setError(null);
      try {
        const res = await api.runStressTest({
          scenario_type: mode,
          decline_pct: pct,
          ticker: mode === "individual_stock" ? ticker : null,
        });
        setResult(res);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Stress simulation failed.");
      } finally {
        setRunning(false);
      }
    },
    []
  );

  useEffect(() => {
    let active = true;
    api
      .getHoldings()
      .then(async (holdRes) => {
        if (!active) return;
        setHoldings(holdRes);
        if (holdRes.length > 0) {
          setSelectedTicker(holdRes[0].ticker);
          const simRes = await api.runStressTest({
            scenario_type: "market_wide",
            decline_pct: 10,
            ticker: null,
          });
          if (active) setResult(simRes);
        }
      })
      .catch((err) => {
        if (!active) return;
        setError(
          err instanceof Error ? err.message : "Failed to initialize stress simulator."
        );
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    const parsed = Number(declinePct);
    if (!Number.isFinite(parsed) || parsed <= 0 || parsed > 100) {
      setError("Decline percentage must be greater than 0 and at most 100.");
      return;
    }
    await executeSimulation(scenarioType, parsed, selectedTicker);
  };

  if (loading) {
    return <PanelSkeleton heightClass="h-96" label="Loading stress simulator" />;
  }

  if (holdings.length === 0) {
    return (
      <EmptyState
        title="No holdings to stress-test"
        description="Add equity holdings before running hypothetical market-wide or single-stock decline scenarios."
      />
    );
  }

  const chartData = result
    ? [
        {
          label: "Current Value",
          value: result.original_portfolio_value,
          fill: "#14B8A6",
        },
        {
          label: "Stressed Value",
          value: result.revised_portfolio_value,
          fill: "#F87171",
        },
      ]
    : [];

  return (
    <div className="space-y-5">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
        <div>
          <h1 className="text-lg font-semibold tracking-tight text-slate-100">
            Market Stress Simulator
          </h1>
          <p className="text-xs text-slate-400">
            Deterministic Python stress calculations across market-wide and single-stock shock scenarios.
          </p>
        </div>
        <span className="inline-flex items-center gap-1.5 self-start sm:self-auto rounded-sm border border-amber-500/30 bg-amber-500/10 px-2.5 py-1 text-[11px] font-medium uppercase tracking-wider text-amber-300">
          <AlertCircle className="h-3.5 w-3.5" aria-hidden="true" />
          Hypothetical Scenario Only
        </span>
      </div>

      {error && <ErrorBanner title="Simulation Error" message={error} />}

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        {/* Controls Panel */}
        <form
          onSubmit={handleSubmit}
          className="lg:col-span-5 rounded-md border border-[#1E293B] bg-[#0F1522] p-5 space-y-5"
        >
          <div>
            <p className="text-xs font-semibold text-slate-200 mb-2">Scenario Mode</p>
            <div className="grid grid-cols-2 gap-2">
              <button
                type="button"
                onClick={() => setScenarioType("market_wide")}
                className={`rounded-md border px-3 py-2 text-xs font-medium text-left transition-colors cursor-pointer ${
                  scenarioType === "market_wide"
                    ? "border-teal-500/60 bg-teal-500/10 text-teal-300"
                    : "border-[#2B3B55] bg-[#090D16] text-slate-300 hover:bg-[#141C2B]"
                }`}
              >
                Market-Wide Decline
                <span className="block text-[10px] text-slate-400 mt-0.5 font-normal">
                  Uniform shock across all holdings
                </span>
              </button>
              <button
                type="button"
                onClick={() => setScenarioType("individual_stock")}
                className={`rounded-md border px-3 py-2 text-xs font-medium text-left transition-colors cursor-pointer ${
                  scenarioType === "individual_stock"
                    ? "border-teal-500/60 bg-teal-500/10 text-teal-300"
                    : "border-[#2B3B55] bg-[#090D16] text-slate-300 hover:bg-[#141C2B]"
                }`}
              >
                Individual Stock
                <span className="block text-[10px] text-slate-400 mt-0.5 font-normal">
                  Isolated single-position shock
                </span>
              </button>
            </div>
          </div>

          {scenarioType === "individual_stock" && (
            <div>
              <label
                htmlFor="stress-ticker"
                className="block text-xs font-medium text-slate-300 mb-1.5"
              >
                Target Holding
              </label>
              <select
                id="stress-ticker"
                value={selectedTicker}
                onChange={(e) => setSelectedTicker(e.target.value)}
                className="w-full rounded-md border border-[#2B3B55] bg-[#090D16] px-3 py-2 text-xs text-slate-100 focus:border-teal-500 focus:outline-none"
              >
                {uniqueTickers.map((tk) => (
                  <option key={tk} value={tk}>
                    {tk}
                  </option>
                ))}
              </select>
            </div>
          )}

          <div>
            <p className="text-xs font-medium text-slate-300 mb-2">
              Scenario Presets
            </p>
            <div className="grid grid-cols-3 gap-2 mb-3">
              {PRESETS.map((pct) => (
                <button
                  key={pct}
                  type="button"
                  onClick={() => {
                    setDeclinePct(String(pct));
                    void executeSimulation(scenarioType, pct, selectedTicker);
                  }}
                  className={`rounded-md border py-1.5 font-numeric text-xs font-medium transition-colors cursor-pointer ${
                    Number(declinePct) === pct
                      ? "border-teal-500/60 bg-teal-500/15 text-teal-300"
                      : "border-[#2B3B55] bg-[#090D16] text-slate-300 hover:bg-[#141C2B]"
                  }`}
                >
                  -{pct}%
                </button>
              ))}
            </div>

            <label
              htmlFor="stress-pct"
              className="block text-xs font-medium text-slate-300 mb-1.5"
            >
              Custom Decline Percentage (%)
            </label>
            <input
              id="stress-pct"
              type="number"
              step="0.5"
              min="0.1"
              max="100"
              required
              value={declinePct}
              onChange={(e) => setDeclinePct(e.target.value)}
              className="font-numeric w-full rounded-md border border-[#2B3B55] bg-[#090D16] px-3 py-2 text-xs text-slate-100 focus:border-teal-500 focus:outline-none"
            />
          </div>

          <button
            type="submit"
            disabled={running}
            className="w-full inline-flex items-center justify-center gap-2 rounded-md bg-teal-600 px-4 py-2 text-xs font-medium text-white hover:bg-teal-500 disabled:opacity-50 focus-visible:outline-2 focus-visible:outline-teal-400 transition-colors cursor-pointer"
          >
            <ShieldAlert className="h-3.5 w-3.5" aria-hidden="true" />
            {running ? "Running Simulation..." : "Run Hypothetical Stress Test"}
          </button>
        </form>

        {/* Results Panel */}
        <div className="lg:col-span-7 rounded-md border border-[#1E293B] bg-[#0F1522] p-5 flex flex-col justify-between space-y-5">
          {result ? (
            <>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 border-b border-[#1E293B] pb-4">
                <div>
                  <p className="text-[11px] uppercase tracking-wider text-slate-400">
                    Original Value
                  </p>
                  <p className="font-numeric text-lg font-semibold text-slate-100 mt-1">
                    {formatCurrency(result.original_portfolio_value)}
                  </p>
                </div>
                <div>
                  <p className="text-[11px] uppercase tracking-wider text-slate-400">
                    Estimated Loss
                  </p>
                  <p className="font-numeric text-lg font-semibold text-red-400 mt-1">
                    {formatSignedCurrency(-result.estimated_loss)}
                  </p>
                </div>
                <div>
                  <p className="text-[11px] uppercase tracking-wider text-slate-400">
                    Remaining Value
                  </p>
                  <p className="font-numeric text-lg font-semibold text-slate-100 mt-1">
                    {formatCurrency(result.revised_portfolio_value)}
                  </p>
                </div>
                <div>
                  <p className="text-[11px] uppercase tracking-wider text-slate-400">
                    Portfolio Impact
                  </p>
                  <p className="font-numeric text-lg font-semibold text-red-400 mt-1">
                    {formatPercent(result.portfolio_change_pct, true)}
                  </p>
                </div>
              </div>

              <div className="h-56 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart
                    data={chartData}
                    margin={{ top: 8, right: 16, left: 8, bottom: 0 }}
                  >
                    <CartesianGrid stroke="#1E293B" strokeDasharray="3 3" vertical={false} />
                    <XAxis
                      dataKey="label"
                      tick={{ fill: "#CBD5E1", fontSize: 12 }}
                      axisLine={{ stroke: "#1E293B" }}
                      tickLine={false}
                    />
                    <YAxis
                      tick={{ fill: "#64748B", fontSize: 11 }}
                      axisLine={false}
                      tickLine={false}
                      width={72}
                      tickFormatter={(v: number) => `$${Math.round(v).toLocaleString()}`}
                    />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: "#0B101B",
                        borderColor: "#2B3B55",
                        borderRadius: "6px",
                        fontSize: "12px",
                      }}
                      formatter={(v) => [formatCurrency(Number(v)), "Portfolio Value"]}
                    />
                    <Bar dataKey="value" radius={[4, 4, 0, 0]} barSize={56}>
                      {chartData.map((entry, idx) => (
                        <Cell key={idx} fill={entry.fill} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>

              <div className="rounded-md border border-[#1E293B] bg-[#090D16] px-4 py-3 text-xs text-slate-300 space-y-1">
                <p className="font-medium text-amber-300">
                  Hypothetical Scenario Summary (
                  {result.scenario_type === "market_wide"
                    ? `Market-Wide -${result.decline_pct}%`
                    : `${result.affected_ticker} -${result.decline_pct}%`}
                  )
                </p>
                {result.affected_holding_value !== null && (
                  <p className="text-slate-400">
                    Affected {result.affected_ticker} current holding value:{" "}
                    <span className="font-numeric text-slate-200">
                      {formatCurrency(result.affected_holding_value)}
                    </span>
                  </p>
                )}
                <p className="text-[11px] text-slate-500">{result.disclaimer}</p>
              </div>
            </>
          ) : (
            <div className="py-12 text-center text-xs text-slate-400">
              Select a scenario and click Run Hypothetical Stress Test.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
