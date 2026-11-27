export interface StockItem {
  id: number;
  ticker: string;
  company_name: string;
  sector: string;
  industry: string;
  exchange: string;
  currency: string;
  latest_price: number | null;
  latest_price_date: string | null;
  observations_count: number;
}

export interface PortfolioMetadata {
  id: number;
  name: string;
  description: string | null;
  base_currency: string;
  is_sample: boolean;
  created_at: string;
  updated_at: string;
}

export interface HoldingItem {
  holding_id: number;
  ticker: string;
  company_name: string;
  sector: string;
  quantity: number;
  purchase_price: number;
  purchase_date: string;
  latest_price: number | null;
  latest_price_date: string | null;
  invested_value: number;
  market_value: number;
  unrealized_pl: number;
  unrealized_pl_pct: number;
  weight_pct: number;
}

export interface HoldingCreatePayload {
  ticker: string;
  quantity: number;
  purchase_price: number;
  purchase_date: string;
}

export interface HoldingUpdatePayload {
  quantity: number;
  purchase_price: number;
  purchase_date: string;
}

export interface PortfolioSummary {
  portfolio: PortfolioMetadata;
  total_market_value: number;
  total_invested_capital: number;
  unrealized_pl: number;
  total_return_pct: number;
  latest_daily_return_pct: number | null;
  holdings_count: number;
  as_of_date: string | null;
  annualized_volatility_pct: number | null;
  max_drawdown_pct: number | null;
  largest_holding_ticker: string | null;
  largest_holding_weight_pct: number | null;
  largest_sector_name: string | null;
  largest_sector_weight_pct: number | null;
  missing_price_tickers: string[];
  is_sample_data: boolean;
}

export interface PerformancePoint {
  snapshot_date: string;
  market_value: number;
  invested_value: number;
  daily_return_pct: number | null;
  cumulative_return_pct: number;
  drawdown_pct: number;
}

export interface PortfolioPerformance {
  portfolio_id: number;
  portfolio_name: string;
  start_date: string | null;
  end_date: string | null;
  aligned_observations: number;
  total_raw_dates: number;
  latest_daily_return_pct: number | null;
  period_return_pct: number | null;
  missing_tickers: string[];
  methodology_note: string;
  points: PerformancePoint[];
}

export interface RiskMetrics {
  portfolio_id: number;
  annualized_volatility_pct: number | null;
  max_drawdown_pct: number | null;
  peak_date: string | null;
  trough_date: string | null;
  best_daily_return_pct: number | null;
  worst_daily_return_pct: number | null;
  observation_start: string | null;
  observation_end: string | null;
  observation_count: number;
  annualization_trading_days: number;
  data_completeness_pct: number;
  missing_tickers: string[];
}

export interface StockExposure {
  ticker: string;
  company_name: string;
  sector: string;
  market_value: number;
  weight_pct: number;
}

export interface SectorExposure {
  sector: string;
  market_value: number;
  weight_pct: number;
  stock_count: number;
}

export interface ExposureData {
  portfolio_id: number;
  stock_exposures: StockExposure[];
  sector_exposures: SectorExposure[];
  largest_sector: SectorExposure | null;
  largest_holding: StockExposure | null;
  top_3_weight_pct: number;
  hhi: number;
  concentration_observations: string[];
}

export interface CorrelationData {
  portfolio_id: number;
  tickers: string[];
  matrix: (number | null)[][];
  observation_count: number;
  start_date: string | null;
  end_date: string | null;
}

export interface StressTestPayload {
  portfolio_id?: number;
  scenario_type: "market_wide" | "individual_stock";
  decline_pct: number;
  ticker?: string | null;
}

export interface StressTestResult {
  portfolio_id: number;
  is_hypothetical: boolean;
  scenario_type: "market_wide" | "individual_stock";
  decline_pct: number;
  affected_ticker: string | null;
  original_portfolio_value: number;
  estimated_loss: number;
  revised_portfolio_value: number;
  portfolio_change_pct: number;
  affected_holding_value: number | null;
  disclaimer: string;
}

export interface TickerDataStatus {
  ticker: string;
  company_name: string;
  sector: string;
  observations_count: number;
  first_date: string | null;
  latest_date: string | null;
  latest_adjusted_close: number | null;
  last_ingestion_status: string | null;
  last_collected_at: string | null;
  last_error_message: string | null;
}

export interface DataStatus {
  data_source: string;
  mode: string;
  total_stocks: number;
  total_price_rows: number;
  latest_market_date: string | null;
  tickers: TickerDataStatus[];
}

export interface DataCollectResult {
  succeeded: number;
  failed: number;
  results: {
    ticker: string;
    status: string;
    records_collected: number;
    error_message: string | null;
  }[];
}

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
}

export interface ToolExecutionTrace {
  tool_name: string;
  arguments: Record<string, unknown>;
  status: "success" | "error";
  summary: string;
}

export interface AIChatResponse {
  reply: string;
  model: string;
  iterations_used: number;
  tools_invoked: ToolExecutionTrace[];
  disclaimer: string;
}

export interface GroundedPriceResponse {
  ticker: string;
  requested_date: string;
  matched_date: string;
  adjusted_close: number;
}
