import {
  fetchWithCache,
  getCachedData,
  invalidateAllClientCache,
} from "@/lib/queryCache";
import type {
  AIChatResponse,
  ChatMessage,
  CorrelationData,
  DataCollectResult,
  DataStatus,
  ExposureData,
  GroundedPriceResponse,
  HoldingCreatePayload,
  HoldingItem,
  HoldingUpdatePayload,
  PortfolioPerformance,
  PortfolioSummary,
  RiskMetrics,
  StockItem,
  StressTestPayload,
  StressTestResult,
} from "@/types/api";

const API_BASE_URL = (
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"
).replace(/\/$/, "");

export class ApiError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const url = `${API_BASE_URL}${path}`;
  let response: Response;
  try {
    response = await fetch(url, {
      ...init,
      headers: {
        "Content-Type": "application/json",
        ...(init?.headers || {}),
      },
      cache: "no-store",
    });
  } catch {
    throw new ApiError(
      `Unable to reach the PortfolioLens backend API at ${API_BASE_URL}. Ensure FastAPI is running.`,
      0
    );
  }

  if (!response.ok) {
    let detail = `Request failed (${response.status})`;
    try {
      const errBody = await response.json();
      if (typeof errBody?.detail === "string") {
        detail = errBody.detail;
      } else if (Array.isArray(errBody?.detail)) {
        detail =
          errBody.detail
            .map((d: { msg?: string }) => d.msg)
            .filter(Boolean)
            .join("; ") || detail;
      }
    } catch {
      // Fallback to status message
    }
    throw new ApiError(detail, response.status);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return response.json() as Promise<T>;
}

const CACHE_KEYS = {
  stocks: "stocks",
  summary: "portfolio:summary",
  performance: "portfolio:performance",
  holdings: "portfolio:holdings",
  risk: "analytics:risk",
  exposure: "analytics:exposure",
  correlationPortfolio: "analytics:correlation:false",
  correlationUniverse: "analytics:correlation:true",
  dataStatus: "data:status",
} as const;

export const apiCache = {
  getStocks: () => getCachedData<StockItem[]>(CACHE_KEYS.stocks),
  getSummary: () => getCachedData<PortfolioSummary>(CACHE_KEYS.summary),
  getPerformance: () =>
    getCachedData<PortfolioPerformance>(CACHE_KEYS.performance),
  getHoldings: () => getCachedData<HoldingItem[]>(CACHE_KEYS.holdings),
  getRisk: () => getCachedData<RiskMetrics>(CACHE_KEYS.risk),
  getExposure: () => getCachedData<ExposureData>(CACHE_KEYS.exposure),
  getCorrelation: (includeUniverse = false) =>
    getCachedData<CorrelationData>(
      includeUniverse
        ? CACHE_KEYS.correlationUniverse
        : CACHE_KEYS.correlationPortfolio
    ),
  getDataStatus: () => getCachedData<DataStatus>(CACHE_KEYS.dataStatus),
};

export const api = {
  getStocks: (force = false) =>
    fetchWithCache(CACHE_KEYS.stocks, () => request<StockItem[]>("/api/stocks"), 60_000, force),
  getGroundedPrice: (ticker: string, targetDate: string) =>
    request<GroundedPriceResponse>(
      `/api/stocks/${encodeURIComponent(ticker)}/grounded-price?target_date=${encodeURIComponent(targetDate)}`
    ),
  getPortfolioSummary: (force = false) =>
    fetchWithCache(
      CACHE_KEYS.summary,
      () => request<PortfolioSummary>("/api/portfolio/summary"),
      60_000,
      force
    ),
  getPortfolioPerformance: (force = false) =>
    fetchWithCache(
      CACHE_KEYS.performance,
      () => request<PortfolioPerformance>("/api/portfolio/performance"),
      60_000,
      force
    ),
  getHoldings: (force = false) =>
    fetchWithCache(
      CACHE_KEYS.holdings,
      () => request<HoldingItem[]>("/api/portfolio/holdings"),
      60_000,
      force
    ),
  createHolding: async (payload: HoldingCreatePayload) => {
    const res = await request<HoldingItem>("/api/portfolio/holdings", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    invalidateAllClientCache();
    return res;
  },
  updateHolding: async (id: number, payload: HoldingUpdatePayload) => {
    const res = await request<HoldingItem>(`/api/portfolio/holdings/${id}`, {
      method: "PUT",
      body: JSON.stringify(payload),
    });
    invalidateAllClientCache();
    return res;
  },
  deleteHolding: async (id: number) => {
    await request<void>(`/api/portfolio/holdings/${id}`, {
      method: "DELETE",
    });
    invalidateAllClientCache();
  },
  getRiskMetrics: (force = false) =>
    fetchWithCache(
      CACHE_KEYS.risk,
      () => request<RiskMetrics>("/api/analytics/risk"),
      60_000,
      force
    ),
  getExposure: (force = false) =>
    fetchWithCache(
      CACHE_KEYS.exposure,
      () => request<ExposureData>("/api/analytics/exposure"),
      60_000,
      force
    ),
  getCorrelation: (includeUniverse = false, force = false) =>
    fetchWithCache(
      includeUniverse
        ? CACHE_KEYS.correlationUniverse
        : CACHE_KEYS.correlationPortfolio,
      () =>
        request<CorrelationData>(
          `/api/analytics/correlation?include_universe=${includeUniverse ? "true" : "false"}`
        ),
      60_000,
      force
    ),
  runStressTest: (payload: StressTestPayload) =>
    request<StressTestResult>("/api/analytics/stress-test", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  getDataStatus: (force = false) =>
    fetchWithCache(
      CACHE_KEYS.dataStatus,
      () => request<DataStatus>("/api/data/status"),
      60_000,
      force
    ),
  collectMarketData: async () => {
    const res = await request<DataCollectResult>("/api/data/collect", {
      method: "POST",
      body: JSON.stringify({ period: "1y" }),
    });
    invalidateAllClientCache();
    return res;
  },
  chatWithAnalyst: (messages: ChatMessage[]) =>
    request<AIChatResponse>("/api/ai/chat", {
      method: "POST",
      body: JSON.stringify({ messages }),
    }),
  getExportCsvUrl: () => `${API_BASE_URL}/api/portfolio/export`,
  prefetchAllTabs: () => {
    void Promise.allSettled([
      api.getStocks(),
      api.getHoldings(),
      api.getRiskMetrics(),
      api.getExposure(),
      api.getCorrelation(false),
      api.getDataStatus(),
    ]);
  },
};
