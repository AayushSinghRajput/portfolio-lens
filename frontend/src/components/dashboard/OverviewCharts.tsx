"use client";

import { useState } from "react";
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { formatCurrency, formatPercent, formatShortDate } from "@/lib/format";
import type { PortfolioPerformance } from "@/types/api";

type ChartMode = "value" | "return" | "drawdown";

export function PerformanceChartPanel({
  performance,
}: {
  performance: PortfolioPerformance;
}) {
  const [mode, setMode] = useState<ChartMode>("value");

  const data = performance.points.map((pt) => ({
    date: pt.snapshot_date,
    value: pt.market_value,
    returnPct: pt.cumulative_return_pct,
    drawdownPct: pt.drawdown_pct,
  }));

  const dataKey =
    mode === "value" ? "value" : mode === "return" ? "returnPct" : "drawdownPct";

  const strokeColor = mode === "drawdown" ? "#F87171" : "#2DD4BF";

  return (
    <section
      aria-label="Historical Portfolio Performance"
      className="rounded-md border border-[#1E293B] bg-[#0F1522] flex flex-col"
    >
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 px-5 py-3.5 border-b border-[#1E293B]">
        <div>
          <h2 className="text-sm font-semibold tracking-tight text-slate-100">
            Historical Performance Reconstruction
          </h2>
          <p className="text-[11px] text-slate-400 mt-0.5">
            {performance.aligned_observations} aligned trading days ·{" "}
            {formatShortDate(performance.start_date)} to{" "}
            {formatShortDate(performance.end_date)}
          </p>
        </div>

        <div
          role="tablist"
          aria-label="Chart metric view"
          className="inline-flex rounded-md border border-[#1E293B] bg-[#090D16] p-0.5 self-start sm:self-auto"
        >
          {(
            [
              { id: "value", label: "Value ($)" },
              { id: "return", label: "Return (%)" },
              { id: "drawdown", label: "Drawdown (%)" },
            ] as const
          ).map((tab) => (
            <button
              key={tab.id}
              type="button"
              role="tab"
              aria-selected={mode === tab.id}
              onClick={() => setMode(tab.id)}
              className={`px-2.5 py-1 text-[11px] font-medium rounded-sm transition-colors cursor-pointer focus-visible:outline-2 focus-visible:outline-teal-400 ${
                mode === tab.id
                  ? "bg-[#141C2B] text-teal-300"
                  : "text-slate-400 hover:text-slate-200"
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      <div className="p-4 sm:p-5">
        {data.length < 2 ? (
          <div className="h-64 flex items-center justify-center text-xs text-slate-400">
            Insufficient aligned historical price observations to render performance series.
          </div>
        ) : (
          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={data} margin={{ top: 8, right: 8, left: 4, bottom: 0 }}>
                <defs>
                  <linearGradient id="plPerfFill" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor={strokeColor} stopOpacity={0.2} />
                    <stop offset="100%" stopColor={strokeColor} stopOpacity={0.0} />
                  </linearGradient>
                </defs>
                <CartesianGrid
                  stroke="#1E293B"
                  strokeDasharray="3 3"
                  vertical={false}
                />
                <XAxis
                  dataKey="date"
                  tick={{ fill: "#64748B", fontSize: 11 }}
                  tickLine={false}
                  axisLine={{ stroke: "#1E293B" }}
                  minTickGap={42}
                  tickFormatter={(v: string) => v.slice(5)}
                />
                <YAxis
                  tick={{ fill: "#64748B", fontSize: 11 }}
                  tickLine={false}
                  axisLine={false}
                  width={64}
                  domain={["auto", "auto"]}
                  tickFormatter={(val: number) =>
                    mode === "value"
                      ? `$${Math.round(val).toLocaleString()}`
                      : `${val.toFixed(1)}%`
                  }
                />
                <Tooltip
                  contentStyle={{
                    backgroundColor: "#0B101B",
                    borderColor: "#2B3B55",
                    borderRadius: "6px",
                    fontSize: "12px",
                    color: "#F1F5F9",
                  }}
                  labelStyle={{ color: "#94A3B8", marginBottom: "4px" }}
                  formatter={(value) => {
                    const num = Number(value);
                    if (mode === "value") return [formatCurrency(num), "Market Value"];
                    if (mode === "return") return [formatPercent(num, true), "Cumulative Return"];
                    return [formatPercent(num, false), "Drawdown"];
                  }}
                />
                <Area
                  type="monotone"
                  dataKey={dataKey}
                  stroke={strokeColor}
                  strokeWidth={1.75}
                  fill="url(#plPerfFill)"
                  dot={false}
                  activeDot={{ r: 3.5, fill: strokeColor }}
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        )}
        <p className="mt-3 text-[11px] text-slate-500 leading-relaxed">
          {performance.methodology_note}
        </p>
      </div>
    </section>
  );
}
