"use client";

import { CheckCircle2, RefreshCw, X, XCircle } from "lucide-react";
import { useEffect, useState } from "react";
import { formatCurrency, formatShortDate } from "@/lib/format";
import { api } from "@/services/api";
import type { DataStatus } from "@/types/api";
import { ErrorBanner } from "@/components/ui/StateBlocks";

export function DataStatusModal({
  onClose,
  onCollected,
}: {
  onClose: () => void;
  onCollected?: () => void;
}) {
  const [statusData, setStatusData] = useState<DataStatus | null>(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [collectBanner, setCollectBanner] = useState<string | null>(null);

  const loadStatus = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await api.getDataStatus();
      setStatusData(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load market data status.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    let active = true;
    api
      .getDataStatus()
      .then((data) => {
        if (!active) return;
        setStatusData(data);
        setError(null);
      })
      .catch((err) => {
        if (!active) return;
        setError(err instanceof Error ? err.message : "Failed to load market data status.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  const handleRefreshCollection = async () => {
    setRefreshing(true);
    setError(null);
    setCollectBanner(null);
    try {
      const result = await api.collectMarketData();
      setCollectBanner(
        `Refresh completed: ${result.succeeded} tickers updated, ${result.failed} failed.`
      );
      await loadStatus();
      onCollected?.();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Market data refresh failed.");
    } finally {
      setRefreshing(false);
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4"
      role="dialog"
      aria-modal="true"
      aria-labelledby="data-status-title"
    >
      <div className="w-full max-w-3xl rounded-md border border-[#2B3B55] bg-[#0F1522] text-slate-100 shadow-2xl max-h-[88vh] flex flex-col">
        <div className="flex items-center justify-between border-b border-[#1E293B] px-5 py-3.5">
          <div>
            <h2 id="data-status-title" className="text-sm font-semibold tracking-tight text-slate-100">
              Market Data Collection Status
            </h2>
            <p className="text-xs text-slate-400 mt-0.5">
              Source: Yahoo Finance (yfinance) · Historical Daily Observations · Neon PostgreSQL
            </p>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close market data status"
            className="rounded-md p-1.5 text-slate-400 hover:bg-[#141C2B] hover:text-slate-100 focus-visible:outline-2 focus-visible:outline-teal-400 cursor-pointer"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <div className="p-5 overflow-y-auto space-y-4">
          {error && <ErrorBanner title="Market data status error" message={error} onRetry={loadStatus} />}

          {collectBanner && (
            <div className="rounded-md border border-teal-500/30 bg-teal-950/30 px-3.5 py-2.5 text-xs text-teal-200">
              {collectBanner}
            </div>
          )}

          {statusData && (
            <>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 border border-[#1E293B] bg-[#090D16] rounded-md p-3.5">
                <div>
                  <p className="text-[11px] uppercase tracking-wider text-slate-400">Tracked Tickers</p>
                  <p className="font-numeric text-base font-semibold text-slate-100 mt-0.5">
                    {statusData.total_stocks}
                  </p>
                </div>
                <div>
                  <p className="text-[11px] uppercase tracking-wider text-slate-400">Stored Bars</p>
                  <p className="font-numeric text-base font-semibold text-slate-100 mt-0.5">
                    {statusData.total_price_rows.toLocaleString()}
                  </p>
                </div>
                <div>
                  <p className="text-[11px] uppercase tracking-wider text-slate-400">Latest Market Date</p>
                  <p className="font-numeric text-base font-semibold text-slate-100 mt-0.5">
                    {formatShortDate(statusData.latest_market_date)}
                  </p>
                </div>
                <div className="flex items-center justify-end">
                  <button
                    type="button"
                    onClick={handleRefreshCollection}
                    disabled={refreshing}
                    className="inline-flex items-center gap-1.5 rounded-md bg-teal-600 px-3 py-1.5 text-xs font-medium text-white hover:bg-teal-500 disabled:opacity-50 focus-visible:outline-2 focus-visible:outline-teal-400 transition-colors cursor-pointer"
                  >
                    <RefreshCw className={`h-3.5 w-3.5 ${refreshing ? "animate-spin" : ""}`} />
                    {refreshing ? "Refreshing..." : "Refresh Data"}
                  </button>
                </div>
              </div>

              <div className="overflow-x-auto border border-[#1E293B] rounded-md">
                <table className="w-full text-left text-xs">
                  <thead className="bg-[#141C2B] text-slate-400 border-b border-[#1E293B]">
                    <tr>
                      <th className="py-2.5 px-3 font-medium">Ticker</th>
                      <th className="py-2.5 px-3 font-medium">Sector</th>
                      <th className="py-2.5 px-3 font-medium text-right">Rows</th>
                      <th className="py-2.5 px-3 font-medium">Window</th>
                      <th className="py-2.5 px-3 font-medium text-right">Latest Adj.</th>
                      <th className="py-2.5 px-3 font-medium text-right">Ingestion</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#1E293B]">
                    {statusData.tickers.map((t) => (
                      <tr key={t.ticker} className="hover:bg-[#141C2B]/60">
                        <td className="py-2 px-3 font-numeric font-semibold text-slate-100">
                          {t.ticker}
                        </td>
                        <td className="py-2 px-3 text-slate-300">{t.sector}</td>
                        <td className="py-2 px-3 text-right font-numeric text-slate-200">
                          {t.observations_count}
                        </td>
                        <td className="py-2 px-3 font-numeric text-slate-400">
                          {t.first_date && t.latest_date
                            ? `${t.first_date} → ${t.latest_date}`
                            : "No data"}
                        </td>
                        <td className="py-2 px-3 text-right font-numeric text-slate-200">
                          {formatCurrency(t.latest_adjusted_close)}
                        </td>
                        <td className="py-2 px-3 text-right">
                          {t.last_ingestion_status === "SUCCESS" ? (
                            <span className="inline-flex items-center gap-1 rounded-sm bg-emerald-500/10 px-1.5 py-0.5 text-[11px] font-medium text-emerald-400">
                              <CheckCircle2 className="h-3 w-3" />
                              OK
                            </span>
                          ) : (
                            <span className="inline-flex items-center gap-1 rounded-sm bg-red-500/10 px-1.5 py-0.5 text-[11px] font-medium text-red-400">
                              <XCircle className="h-3 w-3" />
                              {t.last_ingestion_status || "NONE"}
                            </span>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </>
          )}

          {loading && !statusData && (
            <div className="py-8 text-center text-xs text-slate-400">Loading ingestion records...</div>
          )}
        </div>
      </div>
    </div>
  );
}
