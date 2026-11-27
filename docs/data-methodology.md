# Data Collection & Engineering Methodology

## 1. Selected Stock Universe

PortfolioLens tracks a curated universe of **10 US-listed large-cap equities** spanning 7 GICS-aligned sectors to enable meaningful diversification, concentration, and cross-sector correlation analysis:

| Ticker | Company | Sector |
| --- | --- | --- |
| `AAPL` | Apple Inc. | Technology |
| `MSFT` | Microsoft Corporation | Technology |
| `NVDA` | NVIDIA Corporation | Technology |
| `GOOGL` | Alphabet Inc. | Communication Services |
| `AMZN` | Amazon.com, Inc. | Consumer Discretionary |
| `JPM` | JPMorgan Chase & Co. | Financials |
| `XOM` | Exxon Mobil Corporation | Energy |
| `KO` | The Coca-Cola Company | Consumer Staples |
| `WMT` | Walmart Inc. | Consumer Staples |
| `JNJ` | Johnson & Johnson | Healthcare |

## 2. Why These Companies Were Selected

- **Sector Breadth**: Combines high-beta growth equities (Technology, Communication Services, Consumer Discretionary) with cyclical (Financials, Energy) and defensive equities (Consumer Staples, Healthcare).
- **Analytical Contrast**: Provides clear differences in volatility, drawdown behavior, and pairwise return correlation (e.g., `NVDA` vs. `KO` or `JNJ`).
- **Liquidity & Data Reliability**: All 10 tickers are major US exchange listings (`NASDAQ` / `NYSE`) with deep, consistent daily price histories.

## 3. Data Source

Historical market data is retrieved programmatically from **Yahoo Finance** using the open-source Python library [`yfinance`](https://github.com/ranaroussi/yfinance).

- No Kaggle datasets, prepackaged CSV files, or manually fabricated price series are used.
- Collection operates in **historical daily mode** (approximately 1 calendar year / ~252 trading days), not real-time streaming.

## 4. Collection Pipeline

The collection workflow (`backend/app/services/market_data/collector.py` and `backend/scripts/collect_market_data.py`) runs the following pipeline per ticker:

1. **Initialize Stock Universe**: Query active tickers from the `stocks` table in Neon PostgreSQL.
2. **Fetch Historical Data**: Request daily OHLCV + Adjusted Close bars via `yfinance` (`auto_adjust=False`) with retry handling for transient network/rate-limit errors.
3. **Validate Downloaded Records**: Reject empty DataFrames, missing required columns, non-numeric values, or non-positive (`<= 0`) prices.
4. **Normalize Schema & Types**: Normalize `price_date` to market `DATE` (`YYYY-MM-DD`), convert prices to `NUMERIC(14, 4)` (`Decimal`), and convert volume to `BIGINT`.
5. **Deduplicate**: Drop duplicate dates within a batch before database persistence.
6. **Idempotent Upsert**: Upsert rows into `historical_prices` using PostgreSQL `ON CONFLICT (stock_id, price_date) DO UPDATE`.
7. **Audit Logging**: Record start/completion UTC timestamps, record count, `SUCCESS`/`FAILED` status, and any error message into `data_ingestion_logs`.

## 5. Transformations & Price Basis Policy

- **Raw OHLC Retention**: `open_price`, `high_price`, `low_price`, and `close_price` are stored unadjusted as reference market observations.
- **Adjusted Close Basis**: `adjusted_close` (which accounts for corporate splits and dividend adjustments as reported by Yahoo Finance) is used consistently for portfolio valuation time series, historical return calculations, volatility, drawdown, and correlation analysis.
- **Latest Price Basis**: Current portfolio market valuation uses the latest available `adjusted_close` (falling back to `close_price` only if `adjusted_close` is null) so historical reconstruction and current valuation remain on a consistent price basis.

## 6. Missing & Invalid Value Handling

- **No Zero-Filling**: Missing market prices are never silently replaced with `0`.
- **No Synthetic Interpolation**: Missing trading days or gaps are not linearly interpolated just to smooth charts.
- **Record-Level Filtering**: Individual rows with `NaN` or non-positive `close_price` / `adjusted_close` are dropped and excluded.
- **Per-Ticker Isolation**: If a single ticker fails validation or network retrieval after retries, the error is logged to `data_ingestion_logs` and the pipeline continues processing the remaining tickers.

## 7. Storage in Neon PostgreSQL

All collected data is persisted exclusively in **Neon PostgreSQL**:
- `stocks`: Static universe metadata (`UNIQUE(ticker)`).
- `historical_prices`: Daily price bars (`UNIQUE(stock_id, price_date)` with composite index for range queries).
- `data_ingestion_logs`: Per-ticker ingestion audit trail with UTC timestamps.

## 8. Synthetic Sample Portfolio Construction

The default sample portfolio (`Core US Equity Sample`) is a clearly labelled illustrative portfolio seeded by `backend/scripts/seed_portfolio.py` containing **5 holdings** from the 10-stock universe (`AAPL`, `MSFT`, `NVDA`, `JPM`, `JNJ`).

- Each holding's `purchase_price` is **grounded directly in the actual collected `historical_prices` record** from its chosen `purchase_date` (using `adjusted_close` on or nearest preceding trading day).
- No purchase prices or historical prices are invented.

## 9. Known Limitations

- Yahoo Finance is an unofficial, third-party public market data feed and may occasionally experience rate limits or delayed adjustments.
- Static-holdings portfolio reconstruction assumes fixed current share quantities over the historical lookback window and does not model historical cash deposits/withdrawals, margin, tax lots, brokerage fees, or dividend reinvestment cash flows.
