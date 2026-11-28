"use client";

import {
  Activity,
  Bot,
  Briefcase,
  Database,
  LayoutDashboard,
  Menu,
  ShieldAlert,
  X,
} from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState, type ReactNode } from "react";
import { DataStatusModal } from "@/components/layout/DataStatusModal";
import { formatShortDate } from "@/lib/format";
import { subscribeCacheInvalidation } from "@/lib/queryCache";
import { api, apiCache } from "@/services/api";
import type { DataStatus, PortfolioSummary } from "@/types/api";

const NAV_ITEMS = [
  { href: "/", label: "Overview", icon: LayoutDashboard },
  { href: "/holdings", label: "Holdings", icon: Briefcase },
  { href: "/analytics", label: "Risk Analytics", icon: Activity },
  { href: "/simulator", label: "Stress Simulator", icon: ShieldAlert },
  { href: "/analyst", label: "AI Analyst", icon: Bot },
];

export function AppShell({ children }: { children: ReactNode }) {
  const pathname = usePathname();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [statusModalOpen, setStatusModalOpen] = useState(false);
  const [summary, setSummary] = useState<PortfolioSummary | null>(() =>
    apiCache.getSummary()
  );
  const [dataStatus, setDataStatus] = useState<DataStatus | null>(() =>
    apiCache.getDataStatus()
  );

  const [reloadTick, setReloadTick] = useState(0);

  useEffect(() => {
    return subscribeCacheInvalidation(() => {
      setReloadTick((n) => n + 1);
    });
  }, []);

  useEffect(() => {
    let active = true;
    Promise.all([api.getPortfolioSummary(), api.getDataStatus()])
      .then(([sumRes, dataRes]) => {
        if (!active) return;
        setSummary(sumRes);
        setDataStatus(dataRes);
      })
      .catch(() => {
        // Pages surface specific connection errors; header degrades quietly
      });
    return () => {
      active = false;
    };
  }, [reloadTick]);

  return (
    <div className="min-h-screen bg-[#090D16] text-slate-100 flex">
      {/* Desktop Sidebar */}
      <aside className="hidden lg:flex lg:w-56 lg:flex-col lg:fixed lg:inset-y-0 border-r border-[#1E293B] bg-[#0B101B]">
        <div className="h-14 flex items-center gap-2.5 px-4 border-b border-[#1E293B]">
          <div className="h-7 w-7 rounded-md bg-teal-500/15 border border-teal-500/40 flex items-center justify-center">
            <span className="font-numeric text-xs font-semibold text-teal-400">PL</span>
          </div>
          <div>
            <span className="text-sm font-semibold tracking-tight text-slate-100">
              PortfolioLens
            </span>
            <p className="text-[10px] uppercase tracking-widest text-slate-500">
              Equity Research
            </p>
          </div>
        </div>

        <nav aria-label="Main Navigation" className="flex-1 px-2.5 py-4 space-y-1">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const active = pathname === item.href;
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`flex items-center gap-2.5 rounded-md px-3 py-2 text-xs font-medium transition-colors focus-visible:outline-2 focus-visible:outline-teal-400 ${
                  active
                    ? "bg-[#141C2B] text-teal-300 border border-[#2B3B55]"
                    : "text-slate-400 hover:bg-[#111827] hover:text-slate-100 border border-transparent"
                }`}
              >
                <Icon className="h-4 w-4 shrink-0" aria-hidden="true" />
                <span>{item.label}</span>
              </Link>
            );
          })}
        </nav>

        <div className="p-3 border-t border-[#1E293B] space-y-2">
          <button
            type="button"
            onClick={() => setStatusModalOpen(true)}
            className="w-full flex items-center justify-between rounded-md border border-[#1E293B] bg-[#0F1522] px-3 py-2 text-left hover:border-[#2B3B55] focus-visible:outline-2 focus-visible:outline-teal-400 transition-colors cursor-pointer"
          >
            <div className="flex items-center gap-2 min-w-0">
              <Database className="h-3.5 w-3.5 text-teal-400 shrink-0" aria-hidden="true" />
              <div className="truncate">
                <p className="text-[11px] font-medium text-slate-200 truncate">
                  Yahoo Finance
                </p>
                <p className="font-numeric text-[10px] text-slate-400">
                  {dataStatus?.latest_market_date
                    ? `As of ${dataStatus.latest_market_date}`
                    : "Historical Daily"}
                </p>
              </div>
            </div>
          </button>
        </div>
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-40 lg:hidden flex">
          <div
            className="fixed inset-0 bg-black/70"
            onClick={() => setMobileOpen(false)}
            aria-hidden="true"
          />
          <aside className="relative z-50 w-64 bg-[#0B101B] border-r border-[#1E293B] flex flex-col">
            <div className="h-14 flex items-center justify-between px-4 border-b border-[#1E293B]">
              <span className="text-sm font-semibold tracking-tight">PortfolioLens</span>
              <button
                type="button"
                onClick={() => setMobileOpen(false)}
                aria-label="Close navigation menu"
                className="p-1.5 text-slate-400 hover:text-slate-100 rounded-md cursor-pointer"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
            <nav className="flex-1 px-2.5 py-4 space-y-1">
              {NAV_ITEMS.map((item) => {
                const Icon = item.icon;
                const active = pathname === item.href;
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    onClick={() => setMobileOpen(false)}
                    className={`flex items-center gap-2.5 rounded-md px-3 py-2.5 text-sm font-medium ${
                      active
                        ? "bg-[#141C2B] text-teal-300 border border-[#2B3B55]"
                        : "text-slate-400 hover:bg-[#111827] hover:text-slate-100"
                    }`}
                  >
                    <Icon className="h-4 w-4" aria-hidden="true" />
                    <span>{item.label}</span>
                  </Link>
                );
              })}
            </nav>
          </aside>
        </div>
      )}

      {/* Main Column */}
      <div className="flex-1 lg:pl-56 flex flex-col min-w-0">
        <header className="sticky top-0 z-30 h-14 border-b border-[#1E293B] bg-[#090D16]/95 backdrop-blur-sm px-4 sm:px-6 flex items-center justify-between gap-3">
          <div className="flex items-center gap-3 min-w-0">
            <button
              type="button"
              onClick={() => setMobileOpen(true)}
              aria-label="Open navigation menu"
              className="lg:hidden rounded-md p-1.5 text-slate-400 hover:bg-[#141C2B] hover:text-slate-100 cursor-pointer"
            >
              <Menu className="h-5 w-5" />
            </button>
            <div className="flex items-center gap-2 min-w-0">
              <span className="text-xs sm:text-sm font-semibold text-slate-100 truncate">
                {summary?.portfolio.name || "Core US Equity Sample"}
              </span>
              <span className="hidden sm:inline-flex items-center rounded-sm border border-amber-500/30 bg-amber-500/10 px-1.5 py-0.5 text-[10px] font-medium uppercase tracking-wider text-amber-300">
                Sample Portfolio
              </span>
              <span className="hidden md:inline-flex font-numeric text-[11px] text-slate-500">
                {summary?.portfolio.base_currency || "USD"}
              </span>
            </div>
          </div>

          <div className="flex items-center gap-2.5 shrink-0">
            <button
              type="button"
              onClick={() => setStatusModalOpen(true)}
              className="hidden sm:inline-flex items-center gap-1.5 rounded-md border border-[#1E293B] bg-[#0F1522] px-2.5 py-1 text-[11px] text-slate-300 hover:border-[#2B3B55] focus-visible:outline-2 focus-visible:outline-teal-400 transition-colors cursor-pointer"
            >
              <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
              <span className="font-numeric">
                {dataStatus?.latest_market_date
                  ? `Data ${formatShortDate(dataStatus.latest_market_date)}`
                  : "Data Status"}
              </span>
            </button>

            <Link
              href="/analyst"
              className="inline-flex items-center gap-1.5 rounded-md border border-teal-500/40 bg-teal-500/10 px-3 py-1.5 text-xs font-medium text-teal-300 hover:bg-teal-500/20 focus-visible:outline-2 focus-visible:outline-teal-400 transition-colors"
            >
              <Bot className="h-3.5 w-3.5" aria-hidden="true" />
              <span>AI Analyst</span>
            </Link>
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 max-w-[1440px] w-full mx-auto">
          {children}
        </main>
      </div>

      {statusModalOpen && (
        <DataStatusModal
          onClose={() => setStatusModalOpen(false)}
          onCollected={() => setReloadTick((n) => n + 1)}
        />
      )}
    </div>
  );
}
