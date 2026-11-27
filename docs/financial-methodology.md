# Financial Analytics Methodology

All financial calculations in PortfolioLens are executed deterministically in Python (`backend/app/services/analytics/`) using **NumPy** and **Pandas**. The frontend never computes financial formulas, and the AI agent never performs arithmetic by estimation.

## 1. Consistent Price Basis & Observation Window

- **Price Series**: All historical performance, volatility, drawdown, and correlation metrics use `adjusted_close` from `historical_prices`.
- **Date Alignment**: For portfolio-level time series, stock price series are aligned across trading dates where all held symbols have valid positive prices (inner-join alignment across active holdings so missing ticker observations are never treated as zero prices or zero returns).
- **Empty & Incomplete Data Guards**: All divisions are guarded against zero denominators. Empty portfolios return zeroed summary values and explicit `data_status` metadata indicating insufficient observations.

## 2. Portfolio Valuation & Return Metrics

For holdings $i \in \{1, \dots, n\}$ with share quantity $q_i > 0$, purchase price $P_{i,\text{buy}}$, and latest available price $P_{i,\text{latest}}$:

- **Holding Market Value**:
  $$V_i = q_i \times P_{i,\text{latest}}$$

- **Portfolio Market Value**:
  $$V_{\text{total}} = \sum_{i=1}^{n} V_i$$

- **Invested Capital**:
  $$C_{\text{total}} = \sum_{i=1}^{n} (q_i \times P_{i,\text{buy}})$$

- **Unrealized Profit / Loss (P/L)**:
  $$\text{Unrealized P/L} = V_{\text{total}} - C_{\text{total}}$$

- **Total Return (%)**:
  $$R_{\text{total}} = \begin{cases} \frac{V_{\text{total}} - C_{\text{total}}}{C_{\text{total}}} \times 100 & \text{if } C_{\text{total}} > 0 \\ 0 & \text{otherwise} \end{cases}$$

- **Latest Daily Portfolio Return (%)**:
  On aligned portfolio valuation series $V_t = \sum_{i=1}^n (q_i \times P_{i,t}^{\text{adj}})$:
  $$r_t = \frac{V_t - V_{t-1}}{V_{t-1}}$$
  Daily return is computed only when $V_{t-1} > 0$ and at least 2 aligned trading days exist.

## 3. Historical Portfolio Performance Methodology

- **Simplified Hypothetical Reconstruction**: The historical portfolio performance series reconstructs daily market value $V_t$ across the ~1-year observation window using the **currently configured share quantities** $q_i$ held constant over the window.
- **Separation from Purchase-Date P/L**: Actual unrealized P/L and total return compare current market value against each holding's recorded cost basis ($q_i \times P_{i,\text{buy}}$ from `purchase_date`). If a holding's `purchase_date` is more recent than the start of the 1-year window, the historical reconstruction chart explicitly labels the series as a **constant-holdings backcast** rather than account-level cash-flow performance.

## 4. Risk Metrics

- **Annualized Volatility**:
  Calculated from the sample standard deviation of aligned daily simple returns $r_t$ ($\text{ddof}=1$) scaled by the standard equity market convention of **252 trading days per year**:
  $$\sigma_{\text{annual}} = \text{std}(r_t, \text{ddof}=1) \times \sqrt{252}$$
  Requires at least 2 daily return observations (3 aligned price dates).

- **Maximum Drawdown**:
  Measures the largest peak-to-trough decline over the aligned portfolio value series $V_t$:
  $$\text{Peak}_t = \max_{\tau \le t} V_\tau, \qquad \text{DD}_t = \frac{V_t - \text{Peak}_t}{\text{Peak}_t}$$
  $$\text{Max Drawdown} = \min_t \text{DD}_t$$
  Reported alongside peak date, trough date, and drawdown series for visualization.

## 5. Exposure & Concentration

- **Individual Stock Weight**:
  $$w_i = \frac{V_i}{V_{\text{total}}} \times 100$$

- **Sector Exposure**:
  $$W_s = \sum_{i \in \text{sector } s} w_i$$

- **Concentration Indicators**:
  - Largest single-position weight and top-3 holdings cumulative weight.
  - Herfindahl-Hirschman Index (HHI) summary on weights when relevant to explain diversification level.

## 6. Pairwise Return Correlation

- Computed as the **Pearson correlation coefficient** across daily simple returns $r_{i,t}$ and $r_{j,t}$ for each pair of stocks over their overlapping trading dates:
  $$\rho_{i,j} = \frac{\text{Cov}(r_i, r_j)}{\sigma_i \sigma_j}$$
- Returns `null` if insufficient overlapping return observations exist or either series has zero variance.

## 7. Hypothetical Stress Testing

All stress tests are strictly **hypothetical scenario sensitivity calculations**, not forecasts.

- **Market-Wide Stress Test** (shock $d \in (0, 100]$, presets: `5%`, `10%`, `20%`, or custom):
  $$\text{Estimated Loss} = V_{\text{total}} \times \frac{d}{100}$$
  $$\text{Revised Portfolio Value} = V_{\text{total}} - \text{Estimated Loss}$$
  $$\text{Portfolio Change (\%)} = -d\%$$

- **Individual Stock Stress Test** (target ticker $k$ in portfolio, shock $d \in (0, 100]$):
  $$\text{Holding Loss}_k = V_k \times \frac{d}{100}$$
  $$\text{Revised Portfolio Value} = V_{\text{total}} - \text{Holding Loss}_k$$
  $$\text{Portfolio Change (\%)} = -\frac{\text{Holding Loss}_k}{V_{\text{total}}} \times 100$$

## 8. Known Limitations

- Annualized volatility assumes i.i.d. daily returns and 252 trading days/year; it does not capture fat tails or regime shifts.
- Maximum drawdown reflects only the collected historical window (~1 year) and not multi-decade market crises.
- Single-factor linear stress tests assume zero cross-asset spillover in individual-stock shocks and uniform beta (`1.0`) in market-wide shocks.
