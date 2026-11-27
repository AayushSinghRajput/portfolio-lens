"use client";

import { AlertTriangle, Database, RefreshCw } from "lucide-react";
import type { ReactNode } from "react";

export function PanelSkeleton({
  heightClass = "h-64",
  label = "Loading financial data",
}: {
  heightClass?: string;
  label?: string;
}) {
  return (
    <div
      role="status"
      aria-label={label}
      className={`w-full rounded-md border border-[#1E293B] bg-[#0F1522] p-5 ${heightClass} animate-pulse`}
    >
      <div className="h-3.5 w-36 rounded bg-slate-800/80 mb-4" />
      <div className="h-6 w-48 rounded bg-slate-800/60 mb-6" />
      <div className="space-y-2.5">
        <div className="h-3 w-full rounded bg-slate-800/50" />
        <div className="h-3 w-5/6 rounded bg-slate-800/40" />
        <div className="h-3 w-4/6 rounded bg-slate-800/40" />
      </div>
    </div>
  );
}

export function ErrorBanner({
  title = "Unable to load portfolio data",
  message,
  onRetry,
}: {
  title?: string;
  message: string;
  onRetry?: () => void;
}) {
  return (
    <div
      role="alert"
      className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 rounded-md border border-red-500/30 bg-red-950/20 px-4 py-3 text-sm"
    >
      <div className="flex items-start gap-2.5">
        <AlertTriangle className="h-4 w-4 text-red-400 shrink-0 mt-0.5" aria-hidden="true" />
        <div>
          <p className="font-medium text-red-200">{title}</p>
          <p className="text-red-300/80 text-xs mt-0.5 max-w-prose">{message}</p>
        </div>
      </div>
      {onRetry && (
        <button
          type="button"
          onClick={onRetry}
          className="inline-flex items-center gap-1.5 self-start sm:self-center rounded-md border border-red-400/30 bg-red-950/40 px-3 py-1.5 text-xs font-medium text-red-200 hover:bg-red-900/50 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-teal-400 transition-colors cursor-pointer"
        >
          <RefreshCw className="h-3.5 w-3.5" aria-hidden="true" />
          Retry
        </button>
      )}
    </div>
  );
}

export function EmptyState({
  title,
  description,
  action,
}: {
  title: string;
  description: string;
  action?: ReactNode;
}) {
  return (
    <div className="flex flex-col items-center justify-center rounded-md border border-dashed border-[#2B3B55] bg-[#0F1522]/60 px-6 py-12 text-center">
      <Database className="h-7 w-7 text-slate-500 mb-3" aria-hidden="true" />
      <h3 className="text-sm font-semibold text-slate-200 tracking-tight">{title}</h3>
      <p className="mt-1.5 text-xs text-slate-400 max-w-md leading-relaxed">{description}</p>
      {action && <div className="mt-4">{action}</div>}
    </div>
  );
}
