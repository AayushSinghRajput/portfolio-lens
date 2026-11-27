"use client";

import { Search, X } from "lucide-react";
import { useState, type FormEvent } from "react";
import { api } from "@/services/api";
import type { HoldingItem, StockItem } from "@/types/api";

export function HoldingFormModal({
  stocks,
  editingHolding,
  onClose,
  onSaved,
}: {
  stocks: StockItem[];
  editingHolding: HoldingItem | null;
  onClose: () => void;
  onSaved: () => void;
}) {
  const defaultStock = stocks[0];
  const [ticker, setTicker] = useState(
    editingHolding?.ticker || defaultStock?.ticker || "AAPL"
  );
  const [quantity, setQuantity] = useState(
    editingHolding ? String(editingHolding.quantity) : "10"
  );
  const [purchaseDate, setPurchaseDate] = useState(
    editingHolding?.purchase_date || defaultStock?.latest_price_date || "2026-06-01"
  );
  const [purchasePrice, setPurchasePrice] = useState(
    editingHolding
      ? String(editingHolding.purchase_price)
      : defaultStock?.latest_price
        ? String(defaultStock.latest_price)
        : ""
  );
  const [lookingUp, setLookingUp] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [lookupNote, setLookupNote] = useState<string | null>(null);

  const handleLookupPrice = async () => {
    if (!ticker || !purchaseDate) return;
    setLookingUp(true);
    setError(null);
    setLookupNote(null);
    try {
      const res = await api.getGroundedPrice(ticker, purchaseDate);
      setPurchasePrice(res.adjusted_close.toFixed(2));
      setLookupNote(
        `Matched Yahoo Finance adjusted close on ${res.matched_date}: $${res.adjusted_close.toFixed(2)}`
      );
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "No historical price found for that date."
      );
    } finally {
      setLookingUp(false);
    }
  };

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);

    const parsedQty = Number(quantity);
    const parsedPrice = Number(purchasePrice);
    if (!Number.isFinite(parsedQty) || parsedQty <= 0) {
      setError("Quantity must be greater than zero.");
      return;
    }
    if (!Number.isFinite(parsedPrice) || parsedPrice <= 0) {
      setError("Purchase price must be greater than zero.");
      return;
    }
    if (!purchaseDate) {
      setError("Purchase date is required.");
      return;
    }

    setSubmitting(true);
    try {
      if (editingHolding) {
        await api.updateHolding(editingHolding.holding_id, {
          quantity: parsedQty,
          purchase_price: parsedPrice,
          purchase_date: purchaseDate,
        });
      } else {
        await api.createHolding({
          ticker,
          quantity: parsedQty,
          purchase_price: parsedPrice,
          purchase_date: purchaseDate,
        });
      }
      onSaved();
      onClose();
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Failed to save portfolio holding."
      );
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4"
      role="dialog"
      aria-modal="true"
      aria-labelledby="holding-modal-title"
    >
      <div className="w-full max-w-md rounded-md border border-[#2B3B55] bg-[#0F1522] shadow-2xl">
        <div className="flex items-center justify-between border-b border-[#1E293B] px-5 py-3.5">
          <h2 id="holding-modal-title" className="text-sm font-semibold text-slate-100">
            {editingHolding
              ? `Edit Position (${editingHolding.ticker})`
              : "Add Portfolio Holding"}
          </h2>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close modal"
            className="rounded-md p-1 text-slate-400 hover:bg-[#141C2B] hover:text-slate-100 cursor-pointer"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-5 space-y-4">
          {error && (
            <div className="rounded-md border border-red-500/30 bg-red-950/30 px-3 py-2 text-xs text-red-200">
              {error}
            </div>
          )}

          <div>
            <label
              htmlFor="holding-ticker"
              className="block text-xs font-medium text-slate-300 mb-1.5"
            >
              Stock Symbol (10-Stock Universe)
            </label>
            <select
              id="holding-ticker"
              value={ticker}
              disabled={Boolean(editingHolding)}
              onChange={(e) => setTicker(e.target.value)}
              className="w-full rounded-md border border-[#2B3B55] bg-[#090D16] px-3 py-2 text-xs text-slate-100 disabled:opacity-60 focus:border-teal-500 focus:outline-none"
            >
              {stocks.map((s) => (
                <option key={s.ticker} value={s.ticker}>
                  {s.ticker} — {s.company_name} ({s.sector})
                </option>
              ))}
            </select>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label
                htmlFor="holding-qty"
                className="block text-xs font-medium text-slate-300 mb-1.5"
              >
                Shares
              </label>
              <input
                id="holding-qty"
                type="number"
                step="0.0001"
                min="0.0001"
                required
                value={quantity}
                onChange={(e) => setQuantity(e.target.value)}
                className="font-numeric w-full rounded-md border border-[#2B3B55] bg-[#090D16] px-3 py-2 text-xs text-slate-100 focus:border-teal-500 focus:outline-none"
              />
            </div>

            <div>
              <label
                htmlFor="holding-date"
                className="block text-xs font-medium text-slate-300 mb-1.5"
              >
                Purchase Date
              </label>
              <input
                id="holding-date"
                type="date"
                required
                value={purchaseDate}
                onChange={(e) => setPurchaseDate(e.target.value)}
                className="font-numeric w-full rounded-md border border-[#2B3B55] bg-[#090D16] px-3 py-2 text-xs text-slate-100 focus:border-teal-500 focus:outline-none"
              />
            </div>
          </div>

          <div>
            <div className="flex items-center justify-between mb-1.5">
              <label
                htmlFor="holding-price"
                className="text-xs font-medium text-slate-300"
              >
                Purchase Price (USD)
              </label>
              <button
                type="button"
                onClick={handleLookupPrice}
                disabled={lookingUp}
                className="inline-flex items-center gap-1 text-[11px] font-medium text-teal-400 hover:text-teal-300 disabled:opacity-50 cursor-pointer"
              >
                <Search className="h-3 w-3" />
                {lookingUp ? "Looking up..." : "Use Historical Price"}
              </button>
            </div>
            <input
              id="holding-price"
              type="number"
              step="0.01"
              min="0.01"
              required
              value={purchasePrice}
              onChange={(e) => setPurchasePrice(e.target.value)}
              className="font-numeric w-full rounded-md border border-[#2B3B55] bg-[#090D16] px-3 py-2 text-xs text-slate-100 focus:border-teal-500 focus:outline-none"
            />
            {lookupNote && (
              <p className="mt-1.5 text-[11px] text-teal-300">{lookupNote}</p>
            )}
          </div>

          <div className="flex items-center justify-end gap-2 pt-2 border-t border-[#1E293B]">
            <button
              type="button"
              onClick={onClose}
              className="rounded-md border border-[#2B3B55] px-3 py-1.5 text-xs font-medium text-slate-300 hover:bg-[#141C2B] cursor-pointer"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={submitting}
              className="rounded-md bg-teal-600 px-3.5 py-1.5 text-xs font-medium text-white hover:bg-teal-500 disabled:opacity-50 cursor-pointer"
            >
              {submitting
                ? "Saving..."
                : editingHolding
                  ? "Save Changes"
                  : "Add Holding"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
