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
        detail = errBody.detail.map((d: { msg?: string }) => d.msg).filter(Boolean).join("; ") || detail;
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

export const api = {
  getStocks: () => request<StockItem[]>("/api/stocks"),
  getGroundedPrice: (ticker: string, targetDate: string) =>
    request<GroundedPriceResponse>(
      `/api/stocks/${encodeURIComponent(ticker)}/grounded-price?target_date=${encodeURIComponent(targetDate)}`
    ),
  getPortfolioSummary: () => request<PortfolioSummary>("/api/portfolio/summary"),
  getPortfolioPerformance: () =>
    request<PortfolioPerformance>("/api/portfolio/performance"),
  getHoldings: () => request<HoldingItem[]>("/api/portfolio/holdings"),
  createHolding: (payload: HoldingCreatePayload) =>
    request<HoldingItem>("/api/portfolio/holdings", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  updateHolding: (id: number, payload: HoldingUpdatePayload) =>
    request<HoldingItem>(`/api/portfolio/holdings/${id}`, {
      method: "PUT",
      body: JSON.stringify(payload),
    }),
  deleteHolding: (id: number) =>
    request<void>(`/api/portfolio/holdings/${id}`, {
      method: "DELETE",
    }),
  getRiskMetrics: () => request<RiskMetrics>("/api/analytics/risk"),
  getExposure: () => request<ExposureData>("/api/analytics/exposure"),
  getCorrelation: (includeUniverse = false) =>
    request<CorrelationData>(
      `/api/analytics/correlation?include_universe=${includeUniverse ? "true" : "false"}`
    ),
  runStressTest: (payload: StressTestPayload) =>
    request<StressTestResult>("/api/analytics/stress-test", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  getDataStatus: () => request<DataStatus>("/api/data/status"),
  collectMarketData: () =>
    request<DataCollectResult>("/api/data/collect", {
      method: "POST",
      body: JSON.stringify({ period: "1y" }),
    }),
  chatWithAnalyst: (messages: ChatMessage[]) =>
    request<AIChatResponse>("/api/ai/chat", {
      method: "POST",
      body: JSON.stringify({ messages }),
    }),
  getExportCsvUrl: () => `${API_BASE_URL}/api/portfolio/export`,
};
