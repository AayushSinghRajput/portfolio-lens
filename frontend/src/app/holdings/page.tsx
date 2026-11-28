"use client";

import { Download, Pencil, Plus, Trash2 } from "lucide-react";
import { useCallback, useEffect, useState } from "react";
import { HoldingFormModal } from "@/components/holdings/HoldingFormModal";
import { EmptyState, ErrorBanner, PanelSkeleton } from "@/components/ui/StateBlocks";
import {
  formatCurrency,
  formatPercent,
  formatShares,
  formatShortDate,
  formatSignedCurrency,
} from "@/lib/format";
import { api, apiCache } from "@/services/api";
import type { HoldingItem, PortfolioSummary, StockItem } from "@/types/api";

export default function HoldingsPage() {
  const [holdings, setHoldings] = useState<HoldingItem[]>(
    () => apiCache.getHoldings() ?? []
  );
  const [stocks, setStocks] = useState<StockItem[]>(
    () => apiCache.getStocks() ?? []
  );
  const [summary, setSummary] = useState<PortfolioSummary | null>(() =>
    apiCache.getSummary()
  );
  const [loading, setLoading] = useState(
    () => !(apiCache.getHoldings() && apiCache.getStocks() && apiCache.getSummary())
  );
  const [error, setError] = useState<string | null>(null);
  const [modalOpen, setModalOpen] = useState(false);
  const [editingHolding, setEditingHolding] = useState<HoldingItem | null>(null);
  const [deletingId, setDeletingId] = useState<number | null>(null);

  const [reloadTick, setReloadTick] = useState(0);

  const loadData = useCallback(() => {
    setError(null);
    setReloadTick((n) => n + 1);
  }, []);

  useEffect(() => {
    let active = true;
    const force = reloadTick > 0;
    Promise.all([
      api.getHoldings(force),
      api.getStocks(force),
      api.getPortfolioSummary(force),
    ])
      .then(([holdRes, stockRes, sumRes]) => {
        if (!active) return;
        setHoldings(holdRes);
        setStocks(stockRes);
        setSummary(sumRes);
        setError(null);
      })
      .catch((err) => {
        if (!active) return;
        setError(
          err instanceof Error ? err.message : "Failed to load holdings data."
        );
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [reloadTick]);

  const handleRemove = async (holding: HoldingItem) => {
    setDeletingId(holding.holding_id);
    setError(null);
    try {
      await api.deleteHolding(holding.holding_id);
      await loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to delete holding.");
    } finally {
      setDeletingId(null);
    }
  };

  if (loading) {
    return <PanelSkeleton heightClass="h-96" label="Loading holdings table" />;
  }

  return (
    <div className="space-y-5">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-lg font-semibold tracking-tight text-slate-100">
            Holdings Management
          </h1>
          <p className="text-xs text-slate-400">
            Manage equity positions in the sample portfolio from the curated 10-stock US universe.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <a
            href={api.getExportCsvUrl()}
            className="inline-flex items-center gap-1.5 rounded-md border border-[#2B3B55] bg-[#0F1522] px-3 py-1.5 text-xs font-medium text-slate-200 hover:bg-[#141C2B] transition-colors"
          >
            <Download className="h-3.5 w-3.5 text-slate-400" />
            Export CSV
          </a>
          <button
            type="button"
            onClick={() => {
              setEditingHolding(null);
              setModalOpen(true);
            }}
            className="inline-flex items-center gap-1.5 rounded-md bg-teal-600 px-3.5 py-1.5 text-xs font-medium text-white hover:bg-teal-500 focus-visible:outline-2 focus-visible:outline-teal-400 transition-colors cursor-pointer"
          >
            <Plus className="h-3.5 w-3.5" />
            Add Holding
          </button>
        </div>
      </div>

      {error && <ErrorBanner message={error} onRetry={loadData} />}

      {summary && holdings.length > 0 && (
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 rounded-md border border-[#1E293B] bg-[#0F1522] p-4">
          <div>
            <p className="text-[11px] uppercase tracking-wider text-slate-400">Total Value</p>
            <p className="font-numeric text-base font-semibold text-slate-100 mt-0.5">
              {formatCurrency(summary.total_market_value)}
            </p>
          </div>
          <div>
            <p className="text-[11px] uppercase tracking-wider text-slate-400">Invested Capital</p>
            <p className="font-numeric text-base font-semibold text-slate-100 mt-0.5">
              {formatCurrency(summary.total_invested_capital)}
            </p>
          </div>
          <div>
            <p className="text-[11px] uppercase tracking-wider text-slate-400">Unrealized P/L</p>
            <p
              className={`font-numeric text-base font-semibold mt-0.5 ${
                summary.unrealized_pl >= 0 ? "text-emerald-400" : "text-red-400"
              }`}
            >
              {formatSignedCurrency(summary.unrealized_pl)}
            </p>
          </div>
          <div>
            <p className="text-[11px] uppercase tracking-wider text-slate-400">Positions</p>
            <p className="font-numeric text-base font-semibold text-slate-100 mt-0.5">
              {summary.holdings_count}
            </p>
          </div>
        </div>
      )}

      {holdings.length === 0 ? (
        <EmptyState
          title="No holdings in portfolio"
          description="Add a stock from the 10-company US equity universe to populate portfolio valuation and risk analytics."
          action={
            <button
              type="button"
              onClick={() => {
                setEditingHolding(null);
                setModalOpen(true);
              }}
              className="inline-flex items-center gap-1.5 rounded-md bg-teal-600 px-3.5 py-2 text-xs font-medium text-white hover:bg-teal-500 cursor-pointer"
            >
              <Plus className="h-3.5 w-3.5" />
              Add First Holding
            </button>
          }
        />
      ) : (
        <div className="rounded-md border border-[#1E293B] bg-[#0F1522] overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-[#141C2B] text-slate-400 border-b border-[#1E293B]">
                <tr>
                  <th className="py-3 px-4 font-medium">Company</th>
                  <th className="py-3 px-4 font-medium">Ticker</th>
                  <th className="py-3 px-4 font-medium text-right">Shares</th>
                  <th className="py-3 px-4 font-medium text-right">Avg Purchase Price</th>
                  <th className="py-3 px-4 font-medium text-right">Purchase Date</th>
                  <th className="py-3 px-4 font-medium text-right">Latest Price</th>
                  <th className="py-3 px-4 font-medium text-right">Market Value</th>
                  <th className="py-3 px-4 font-medium text-right">Unrealized P/L</th>
                  <th className="py-3 px-4 font-medium text-right">Weight</th>
                  <th className="py-3 px-4 font-medium text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#1E293B]">
                {holdings.map((h) => {
                  const pos = h.unrealized_pl >= 0;
                  return (
                    <tr
                      key={h.holding_id}
                      className="hover:bg-[#141C2B]/70 transition-colors"
                    >
                      <td className="py-3 px-4">
                        <div className="font-medium text-slate-100">{h.company_name}</div>
                        <div className="text-[11px] text-slate-400">{h.sector}</div>
                      </td>
                      <td className="py-3 px-4 font-numeric font-semibold text-teal-300">
                        {h.ticker}
                      </td>
                      <td className="py-3 px-4 text-right font-numeric text-slate-200">
                        {formatShares(h.quantity)}
                      </td>
                      <td className="py-3 px-4 text-right font-numeric text-slate-300">
                        {formatCurrency(h.purchase_price)}
                      </td>
                      <td className="py-3 px-4 text-right font-numeric text-slate-400">
                        {formatShortDate(h.purchase_date)}
                      </td>
                      <td className="py-3 px-4 text-right font-numeric text-slate-200">
                        {formatCurrency(h.latest_price)}
                      </td>
                      <td className="py-3 px-4 text-right font-numeric font-medium text-slate-100">
                        {formatCurrency(h.market_value)}
                      </td>
                      <td
                        className={`py-3 px-4 text-right font-numeric font-medium ${
                          pos ? "text-emerald-400" : "text-red-400"
                        }`}
                      >
                        <div>{formatSignedCurrency(h.unrealized_pl)}</div>
                        <div className="text-[11px] opacity-85">
                          {formatPercent(h.unrealized_pl_pct, true)}
                        </div>
                      </td>
                      <td className="py-3 px-4 text-right font-numeric text-slate-200">
                        {h.weight_pct.toFixed(2)}%
                      </td>
                      <td className="py-3 px-4 text-right">
                        <div className="inline-flex items-center gap-1">
                          <button
                            type="button"
                            onClick={() => {
                              setEditingHolding(h);
                              setModalOpen(true);
                            }}
                            aria-label={`Edit ${h.ticker}`}
                            className="rounded-md p-1.5 text-slate-400 hover:bg-[#1E293B] hover:text-slate-100 focus-visible:outline-2 focus-visible:outline-teal-400 cursor-pointer"
                          >
                            <Pencil className="h-3.5 w-3.5" />
                          </button>
                          <button
                            type="button"
                            disabled={deletingId === h.holding_id}
                            onClick={() => void handleRemove(h)}
                            aria-label={`Remove ${h.ticker}`}
                            className="rounded-md p-1.5 text-slate-400 hover:bg-red-950/60 hover:text-red-300 disabled:opacity-50 focus-visible:outline-2 focus-visible:outline-teal-400 cursor-pointer"
                          >
                            <Trash2 className="h-3.5 w-3.5" />
                          </button>
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {modalOpen && (
        <HoldingFormModal
          key={editingHolding?.holding_id ?? "new"}
          stocks={stocks}
          editingHolding={editingHolding}
          onClose={() => setModalOpen(false)}
          onSaved={loadData}
        />
      )}
    </div>
  );
}
