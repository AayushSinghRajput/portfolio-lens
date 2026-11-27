Understood, Aayush. We're changing the approach: **you don't need me to implement the code. You need me to act as the technical project architect and prepare a complete implementation specification that you can give directly to Google Antigravity.**

Antigravity should be responsible for planning, coding, database setup, financial calculations, AI agent integration, testing, and documentation.

I also agree with your UI requirement. We should explicitly prevent Antigravity from producing the usual generic AI-generated dashboard: purple gradients, excessive rounded cards, meaningless charts, repetitive layouts, and generic chatbot components.

We'll give it a detailed product brief, engineering requirements, design direction, agent skills requirements, execution sequence, acceptance criteria, and final submission checklist.

# **PortfolioLens — Master Implementation Blueprint**

[Investment portfolio dashboard Images - Free Download on Magnific (formerly Freepik)](https://images.openai.com/static-rsc-4/SAOMrw8qHbCEfhAYONDeaczXxRUZ9E2Z0gREvZy36y1QR-MGtpIZVYVDY3nfO4nJYkx6UGJcxaPbhwRoaJPQNb-h9dPFwHZTCgRxVopxFA2--z_vJr_lRpymUkmh3s1DMDaRchBp01DiFwomjoy5lp0YOYaXFW-4m3CkcLLahsM?purpose=inline)

[STOq TERMINAL — Stock Research & Risk Analytics for Value Investors](https://images.openai.com/static-rsc-4/hY4IpSwHvHwB-3iC34PcNMWGJUVoYd7-jdIt-D_gZQFrMe6q6_ZWha2Gq1BrnceEO7F3g0Jn0os6DouaSXkkNJHXSDx1ekJTIF9zVxoefmkyQ9mTNyKRZocdWSbu2BeG10gRKDcHulVjbw5BUZoP-BlCiWA7feEwXmZnmjp-3l0?purpose=inline)

[UI kit, Product Design System — Anna Rovedo](https://images.openai.com/static-rsc-4/n4mW-z12EPO7KsqCd07RcmJST3IhV7x3L69CBo0nm3d6B26tzFpMCt7IUTr4OOGTy8Qe3Lahmqscz3VjipWZ7cg41fJ80d5XijROhY0ndSohgpiU5SITZqJSPNl0bWCksBFj9z8oZOrc-pWsTQ_fTN98SxOHC9Cx1vpBW25rM2Q?purpose=inline)

16

Implementation-ready specification

Antigravity

Monorepo

**Project:** PortfolioLens

**Product type:** AI-powered stock portfolio analytics and risk intelligence platform.

**Deadline:** November 30, 2026.

**Development mode:** Autonomous AI coding agent with milestone-based implementation and human approval for external actions.

## **1. Instructions for Antigravity**

The first thing Antigravity should understand is that this is not a simple frontend generation task.

It must behave as a software engineering agent responsible for delivering a complete, functional application.

Its responsibilities include:

1. Understand the complete project requirements before coding.
2. Inspect its installed skills and available tools.
3. Install or enable suitable skills if necessary and permitted.
4. Create the architecture and implementation plan.
5. Implement the application in milestones.
6. Run and verify the application after each milestone.
7. Fix errors instead of leaving TODOs or mocked functionality.
8. Maintain meaningful Git commits.
9. Prepare complete documentation.
10. Verify the final repository against the acceptance criteria.

**Critical instruction:** Antigravity must not consider a feature complete merely because its UI exists. Every displayed metric, chart, button, API, and AI tool must be connected to actual working functionality or explicitly identified as a demo/illustrative element.

# **2. Agent skills and capabilities**

This is particularly important because you specifically want Antigravity to use skills instead of relying entirely on its default coding behavior.

Before implementation, instruct it to inspect its global and project-level skill directories, installed extensions, and available MCP tools.

### **Required skill categories**

| Skill category              | Purpose                                    | Priority  |
| --------------------------- | ------------------------------------------ | --------- |
| Next.js / React engineering | Frontend architecture and implementation   | Essential |
| UI/UX design                | Professional product interface             | Essential |
| Frontend design             | Avoid generic AI-generated layouts         | Essential |
| Python / FastAPI            | Backend engineering                        | Essential |
| PostgreSQL / SQLAlchemy     | Database architecture                      | Essential |
| Financial analysis          | Correct financial metrics and calculations | Essential |
| AI agent / tool calling     | DeepSeek agent implementation              | Essential |
| Software testing            | Unit and integration testing               | Essential |
| Git / GitHub                | Repository management and commits          | Essential |
| Technical documentation     | README and architecture documentation      | Essential |

### **Additional useful skills**

- Data engineering and ETL pipelines.
- Data visualization and chart design.
- Security best practices.
- Responsive web design.
- Accessibility and semantic HTML.
- API integration and error handling.

### **Skill discovery and installation instructions**

Antigravity must follow this sequence:

1. Inspect all currently installed skills and their descriptions.
2. Identify which required skill categories are already covered.
3. Search its supported skill marketplace, extension marketplace, or official skill sources for missing capabilities.
4. Install missing skills in its global environment where supported and permitted.
5. Prefer official, trusted, well-maintained skill sources.
6. If global installation is unavailable, use project-level skills or documented instructions.
7. Read the full instructions of relevant skills before implementation.
8. Verify that each skill is actually available and usable.
9. Record the skills used and their purpose in `docs/agent-workflow.md`.

Do not install random or unverified skill packages. Inspect their contents and permissions before installation. Never expose API keys or other credentials to a skill installer.

**Important:** Skills should guide implementation, not override the project's requirements, financial correctness, security rules, or testing criteria.

# **3. Product requirements and functional specification**

## **3.1 Product definition**

PortfolioLens is a single-user, demo-first portfolio analytics application that helps investors understand the performance, diversification, and historical risk of their equity holdings.

The initial version will support a curated selection of 10 US-listed stocks.

The application will have one preconfigured sample portfolio, with the ability to modify holdings.

### **Primary product objectives**

- Convert historical stock market data into portfolio-level financial insights.
- Calculate meaningful financial risk indicators.
- Help users understand portfolio concentration.
- Allow hypothetical stress testing.
- Provide an AI assistant that answers questions using actual backend calculations.

### **Explicitly out of scope**

Antigravity must not introduce:

- Real stock trading.
- Brokerage or exchange integrations.
- Financial transactions.
- Payment systems.
- User authentication.
- Multi-user account management.
- Stock price prediction models.
- Investment recommendations or buy/sell signals.
- Real-time trading feeds.
- Unnecessary microservices.

## **3.2 Functional requirements**

| ID    | Requirement                              | Priority |
| ----- | ---------------------------------------- | -------- |
| FR-01 | Display portfolio overview               | P0       |
| FR-02 | Display portfolio historical performance | P0       |
| FR-03 | Manage sample portfolio holdings         | P0       |
| FR-04 | Collect historical market data           | P0       |
| FR-05 | Calculate portfolio returns              | P0       |
| FR-06 | Calculate historical volatility          | P0       |
| FR-07 | Calculate maximum drawdown               | P0       |
| FR-08 | Calculate stock and sector exposure      | P0       |
| FR-09 | Provide market stress simulation         | P0       |
| FR-10 | Provide DeepSeek AI agent                | P0       |
| FR-11 | Provide stock correlation analysis       | P1       |
| FR-12 | Display data collection status           | P1       |
| FR-13 | Export analytical results as CSV         | P2       |

P0 features are mandatory for submission. P1 features should be implemented after P0. P2 features are optional.

# **4. Monorepo architecture and repository structure**

Antigravity must create one public GitHub repository.

Repository name:

`portfoliolens`

Use a clean monorepo structure with independent frontend and backend applications.

```
portfoliolens/
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── app/
│   │   │   ├── page.tsx
│   │   │   ├── holdings/
│   │   │   ├── analytics/
│   │   │   ├── simulator/
│   │   │   └── analyst/
│   │   │
│   │   ├── components/
│   │   │   ├── layout/
│   │   │   ├── dashboard/
│   │   │   ├── holdings/
│   │   │   ├── analytics/
│   │   │   ├── simulator/
│   │   │   └── analyst/
│   │   │
│   │   ├── hooks/
│   │   ├── lib/
│   │   ├── services/
│   │   ├── types/
│   │   └── styles/
│   │
│   ├── package.json
│   └── .env.example
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   │   ├── market_data/
│   │   │   ├── portfolio/
│   │   │   ├── analytics/
│   │   │   └── ai_agent/
│   │   └── main.py
│   │
│   ├── scripts/
│   │   ├── collect_market_data.py
│   │   ├── seed_stocks.py
│   │   └── seed_portfolio.py
│   │
│   ├── tests/
│   │   ├── unit/
│   │   ├── integration/
│   │   └── fixtures/
│   │
│   ├── alembic/
│   ├── requirements.txt
│   └── .env.example
│
├── docs/
│   ├── architecture.md
│   ├── data-methodology.md
│   ├── financial-methodology.md
│   ├── ai-agent.md
│   ├── agent-workflow.md
│   └── screenshots/
│
├── .gitignore
├── README.md
├── LICENSE
└── CONTRIBUTING.md
```

Antigravity may adjust the structure if there is a strong engineering reason, but it must maintain clear separation between frontend, backend, data collection, financial calculations, and AI orchestration.

## **4.1 Architectural principles**

- Use a modular monolithic architecture.
- Keep financial calculations independent from HTTP endpoints.
- Keep database access inside dedicated repository/service layers.
- Use Pydantic schemas for API validation.
- Use SQLAlchemy for database interactions.
- Use Alembic for migrations.
- Avoid unnecessary abstractions.
- Avoid duplicated business logic.
- Use typed frontend API responses.
- Keep secrets on the backend only.

## **4.2 Backend layering**

The preferred request flow:

```
API Route
   |
   v
Pydantic Validation
   |
   v
Service Layer
   |
   +---- Portfolio Service
   |
   +---- Analytics Service
   |
   +---- Market Data Service
   |
   +---- AI Agent Service
   |
   v
Repository / SQLAlchemy
   |
   v
Neon PostgreSQL
```

# **5. Database specification**

Use Neon PostgreSQL as the only persistent database.

Do not use SQLite as a secondary application database.

Use:

- SQLAlchemy 2.x.
- Psycopg PostgreSQL driver.
- Alembic migrations.
- Environment-based database configuration.

### **Required tables**

**1.&#x20;**`stocks`

Stores the supported stock universe.

Fields:

- `id`
- `ticker`
- `company_name`
- `sector`
- `industry`
- `exchange`
- `currency`
- `created_at`

Unique constraint: `ticker`.

**2.&#x20;**`historical_prices`

Stores collected daily stock prices.

Fields:

- `id`
- `stock_id`
- `price_date`
- `open_price`
- `high_price`
- `low_price`
- `close_price`
- `adjusted_close`
- `volume`
- `created_at`

Unique constraint: `(stock_id, price_date)`.

**3.&#x20;**`portfolios`

Stores the demo portfolio.

Fields:

- `id`
- `name`
- `description`
- `base_currency`
- `created_at`
- `updated_at`

**4.&#x20;**`portfolio_holdings`

Stores the user's illustrative holdings.

Fields:

- `id`
- `portfolio_id`
- `stock_id`
- `quantity`
- `purchase_price`
- `purchase_date`
- `created_at`
- `updated_at`

**5.&#x20;**`portfolio_snapshots`

Stores daily historical portfolio valuations.

Fields:

- `id`
- `portfolio_id`
- `snapshot_date`
- `market_value`
- `invested_value`
- `daily_return`
- `created_at`

Unique constraint: `(portfolio_id, snapshot_date)`.

**6.&#x20;**`data_ingestion_logs`

Stores the results of data collection.

Fields:

- `id`
- `ticker`
- `records_collected`
- `status`
- `error_message`
- `collection_started_at`
- `collection_completed_at`

### **Additional database requirements**

- Define foreign keys and appropriate delete behavior.
- Add indexes for ticker/date and portfolio lookups.
- Use appropriate decimal precision for monetary values.
- Prevent duplicate historical prices.
- Use UTC timestamps for operational records and dates appropriate to the market for price observations.
- Create database migrations.
- Seed data using idempotent scripts.
- Never store the DeepSeek API key in PostgreSQL.

### **Initial sample holdings**

Create a sample portfolio containing five companies from the selected stock universe.

Use illustrative quantities and purchase prices.

The purchase prices must be grounded in historical prices from the selected purchase dates, where possible. Do not invent historical market prices.

Mark the portfolio as sample data throughout the application.

# **6. Financial data collection and engineering**

This is a mandatory part of the project and must be implemented carefully.

## **6.1 Data source**

Use Yahoo Finance historical market data through Python's `yfinance` library.

Official project reference:

[https://github.com/ranaroussi/yfinance](https://github.com/ranaroussi/yfinance?utm_source=chatgpt.com)

The data source must be identified in the application documentation.

Do not use Kaggle datasets, downloaded portfolio datasets, or prepackaged historical stock CSVs.

## **6.2 Stock universe**

Use the following 10 stocks:

| Ticker | Company           | Sector                 |
| ------ | ----------------- | ---------------------- |
| AAPL   | Apple             | Technology             |
| MSFT   | Microsoft         | Technology             |
| NVDA   | NVIDIA            | Technology             |
| GOOGL  | Alphabet          | Communication Services |
| AMZN   | Amazon            | Consumer Discretionary |
| JPM    | JPMorgan Chase    | Financials             |
| XOM    | Exxon Mobil       | Energy                 |
| KO     | Coca-Cola         | Consumer Staples       |
| WMT    | Walmart           | Consumer Staples       |
| JNJ    | Johnson & Johnson | Healthcare             |

Verify ticker availability and company classifications before seeding.

## **6.3 Data collection requirements**

Collect approximately one year of daily historical data.

Required fields:

- Date
- Ticker
- Open
- High
- Low
- Close
- Adjusted close
- Volume

Use a consistent adjustment policy.

Prefer adjusted historical prices for return and volatility calculations, while retaining raw OHLC data for reference. Portfolio valuation must use a consistent price basis. Clearly document that a simplified static-holdings portfolio may not fully model dividends, splits, cash flows, or reinvestment.

## **6.4 Collection workflow**

```
Initialize Stock Universe
        |
        v
Fetch Historical Data
        |
        v
Validate Downloaded Records
        |
        v
Normalize Column Names and Types
        |
        v
Handle Missing Values
        |
        v
Check Duplicate Dates
        |
        v
Upsert into Neon PostgreSQL
        |
        v
Write Collection Logs
        |
        v
Report Data Collection Summary
```

## **6.5 Data quality rules**

Antigravity must implement:

- Empty response detection.
- Invalid ticker handling.
- Date normalization.
- Numeric validation.
- Duplicate detection.
- Missing-value handling.
- Retry handling for transient errors.
- Database upsert behavior.
- Per-ticker success/failure reporting.

Do not silently fill missing market prices with zero.

Do not interpolate market prices just to make charts appear complete.

The collector should continue processing other tickers if one ticker fails.

## **6.6 Data collection execution**

Provide a documented command to collect the initial historical dataset.

The initial dataset must be collected before the application is presented as ready.

Provide an additional command to refresh the available historical records.

This is historical data mode, not real-time market streaming.

## **6.7 Data methodology documentation**

`docs/data-methodology.md` must explain:

1. Which companies were selected.
2. Why they were selected.
3. Where the price data came from.
4. How the data was collected.
5. What transformations were applied.
6. How missing and invalid values were handled.
7. How data was stored in Neon.
8. How synthetic portfolio holdings were created.
9. The limitations of the data source.

The README must link to this document.

# **7. Financial analytics specification**

All financial calculations must be implemented in Python.

Do not calculate financial metrics in React components.

Do not use LLM responses as financial calculations.

### **Mandatory metrics**

| Metric                 | Definition                                 | Requirement |
| ---------------------- | ------------------------------------------ | ----------- |
| Portfolio market value | Sum of holding quantities × current prices | Mandatory   |
| Invested capital       | Sum of quantity × purchase price           | Mandatory   |
| Unrealized P/L         | Market value minus invested capital        | Mandatory   |
| Total return           | Unrealized P/L divided by invested capital | Mandatory   |
| Daily return           | Change in portfolio value                  | Mandatory   |
| Annualized volatility  | Standard deviation of daily returns × √252 | Mandatory   |
| Maximum drawdown       | Largest peak-to-trough decline             | Mandatory   |
| Stock weight           | Individual holding value / portfolio value | Mandatory   |
| Sector exposure        | Sum of weights within each sector          | Mandatory   |
| Correlation            | Pairwise historical return correlation     | Recommended |

### **Calculation requirements**

Antigravity must:

- Use NumPy and Pandas where appropriate.
- Ensure division-by-zero protection.
- Handle empty portfolios.
- Handle incomplete market data.
- Use a consistent price series for all calculations.
- Explain the annualization assumption.
- Use a consistent historical observation window.
- Avoid treating missing data as a zero return.
- Distinguish portfolio return from individual stock return.

### **Historical performance methodology**

For the initial MVP, calculate historical portfolio performance using the currently configured share quantities across the selected historical window.

Use a consistent available-price methodology, such as aligned adjusted-close observations.

Document that this is a simplified hypothetical historical portfolio reconstruction, not a complete account-level performance history.

If a holding's purchase date is later than the beginning of the historical window, don't represent it as owned before that date when calculating the investor's actual unrealized return. Keep the simplified historical portfolio reconstruction clearly separate from purchase-date-based P/L.

### **Stress-testing requirements**

Implement two scenarios:

**Market-wide stress test**

- 5% decline.
- 10% decline.
- 20% decline.

The user can also provide a custom decline.

**Individual holding stress test**

- Select a stock.
- Enter a decline percentage.
- Calculate the individual holding loss.
- Calculate the revised portfolio value.

Display:

- Original portfolio value.
- Estimated loss.
- Revised portfolio value.
- Percentage change.

All scenarios must be labelled hypothetical.

### **Financial methodology documentation**

Create `docs/financial-methodology.md`.

Explain every formula, input, assumption, and known limitation.

# **8. AI agent specification — DeepSeek**

The AI agent is a required feature, not an optional enhancement.

Use the DeepSeek API key supplied by the project owner.

Documentation:

[https://api-docs.deepseek.com/](https://api-docs.deepseek.com/?utm_source=chatgpt.com)

Use the current supported DeepSeek model identifier and tool-calling API documented at implementation time. Do not assume a model name without checking the current API documentation.

Use the OpenAI-compatible API interface where appropriate.

## **8.1 Agent identity**

Name:

**PortfolioLens AI — Financial Research Assistant**

Personality:

- Professional.
- Analytical.
- Clear and concise.
- Helpful to beginner investors.
- Careful with financial claims.
- Transparent about uncertainty.

## **8.2 Available tools**

Implement these five tools:

**Tool 1:&#x20;**`get_portfolio_summary`

Returns:

- Portfolio value.
- Invested capital.
- Unrealized P/L.
- Total return.
- Number of holdings.

**Tool 2:&#x20;**`get_risk_metrics`

Returns:

- Annualized volatility.
- Maximum drawdown.
- Historical observation window.
- Data completeness information.

**Tool 3:&#x20;**`get_sector_exposure`

Returns:

- Sector names.
- Sector weights.
- Largest sector.
- Concentration observations.

**Tool 4:&#x20;**`run_stress_test`

Inputs:

- Portfolio ID.
- Scenario type.
- Optional ticker.
- Decline percentage.

Returns:

- Original portfolio value.
- Estimated loss.
- Revised portfolio value.
- Percentage decline.

**Tool 5:&#x20;**`compare_holdings`

Inputs:

- Portfolio ID.
- Two supported ticker symbols.

Returns:

- Historical returns.
- Historical volatility.
- Maximum drawdown.
- Correlation, where available.

## **8.3 Agent execution behavior**

The agent must follow this workflow:

1. Receive a user's question.
2. Send the conversation context and tool definitions to DeepSeek.
3. Receive a normal response or tool-call request.
4. Validate tool names and arguments.
5. Execute only approved Python functions.
6. Send tool results back to DeepSeek.
7. Allow a bounded number of tool-call iterations.
8. Return the final explanation.

Implement a strict maximum iteration count to avoid infinite loops.

## **8.4 Agent safety**

The AI must:

- Never execute arbitrary SQL.
- Never access environment variables through model-generated arguments.
- Never execute arbitrary Python code.
- Never make financial calculations by guessing.
- Never fabricate stock prices or historical metrics.
- Never claim hypothetical scenarios are forecasts.
- Never recommend securities to buy or sell.
- Clearly state when requested data is unavailable.
- Use actual tool outputs as the source of financial figures.

The AI chat must display a useful error message if DeepSeek is unavailable.

The rest of the application must continue working without the LLM.

## **8.5 AI conversation examples**

The finished agent should handle questions such as:

- "How is my portfolio performing?"
- "What is my biggest risk?"
- "Which sector has the highest allocation?"
- "What happens if the entire market falls by 10%?"
- "What happens if NVIDIA falls by 20%?"
- "Compare Apple and Microsoft in my portfolio."
- "Explain maximum drawdown in simple terms."
- "Is my portfolio diversified?"

It must use the appropriate tools when factual portfolio calculations are required.

## **8.6 AI implementation documentation**

Create `docs/ai-agent.md`.

Document:

- LLM provider.
- Model identifier.
- API integration approach.
- Tool definitions.
- Tool-calling lifecycle.
- Prompt strategy.
- Error handling.
- Security boundaries.
- Limitations.

# **9. UI/UX design specification — extremely important**

This is a high-priority requirement.

**The final interface must look like a professionally designed financial software product, not a generic AI-generated dashboard.**

Antigravity must inspect its frontend design skills and use them before implementing the UI.

If it has access to suitable frontend design skills, it must read their instructions and apply them. If the necessary skills are missing, it should search trusted sources for suitable skills, install them globally where supported, and verify their availability.

## **9.1 Visual direction**

The visual direction should be inspired by professional financial research tools and institutional portfolio analytics software.

[UI kit, Product Design System — Anna Rovedo](https://images.openai.com/static-rsc-4/n4mW-z12EPO7KsqCd07RcmJST3IhV7x3L69CBo0nm3d6B26tzFpMCt7IUTr4OOGTy8Qe3Lahmqscz3VjipWZ7cg41fJ80d5XijROhY0ndSohgpiU5SITZqJSPNl0bWCksBFj9z8oZOrc-pWsTQ_fTN98SxOHC9Cx1vpBW25rM2Q?purpose=inline)

[Signal Sigma – Investment Research Platform by K&Z Design on Dribbble](https://images.openai.com/static-rsc-4/DhkjezY9tgt5JgG9wkEOgsiUgXsZuaN_u_0bFFTg0syPJ4jKK7CUgh6LW-PB6gmQsvjgn7xwjidRFmRldchy4LR1tJ6pcr31Dp6kSrxrLjRhF56OUVjk-lj-dbrfbNzaDe5wZ3RKh7wPgxt4SzL-hxhi5BUQxy3OVC8B6OugrAs?purpose=inline)

[Free and low cost alternatives to Bloomberg | Hudson Labs](https://images.openai.com/static-rsc-4/w-j1lbIndFf-xywH-KBaJ3TwzUypV7vsnN2MH1sz4oqHqeLpi936DkZn6grn8DZbUsbiQjZs1RKhjoQON2fKBE_qCzckMYWR7K-U_gf1f9Q5WYVr0B5Hg6_eX7hwTnal2e8EZZo174KjuL7lPpFycbBOdfAy9aXjjHuYvuKT2gA?purpose=inline)

16

Use the following design characteristics:

| Design element     | Direction                                     |
| ------------------ | --------------------------------------------- |
| Overall aesthetic  | Institutional fintech                         |
| Layout             | Structured and information-dense              |
| Primary background | Deep navy or charcoal                         |
| Secondary surfaces | Subtle slate tones                            |
| Accent             | Restrained teal or blue                       |
| Positive values    | Muted green                                   |
| Negative values    | Muted red                                     |
| Typography         | Professional sans-serif with tabular numerals |
| Charts             | Minimal, precise and readable                 |
| Borders            | Subtle and purposeful                         |
| Shadows            | Minimal                                       |
| Radius             | Mostly restrained, consistent                 |
| Spacing            | Deliberate and balanced                       |

Suggested font families:

- Inter.
- Geist.
- IBM Plex Sans.
- IBM Plex Mono for financial figures and technical data.

Antigravity may choose an appropriate combination.

### **Design must avoid**

**Prohibited generic design patterns**

- Purple/pink gradients everywhere.
- Excessive glassmorphism.
- Random floating decorative elements.
- Oversized rounded cards for every metric.
- Every section having identical card layouts.
- Huge headings wasting valuable dashboard space.
- Unnecessary emoji as interface icons.
- Fake terminal aesthetics.
- Excessive animations.
- Generic AI chatbot landing-page design.
- Random charts without analytical purpose.
- Placeholder statistics or invented financial data.

### **Design quality expectations**

The interface must:

- Establish a clear visual hierarchy.
- Prioritize financial information.
- Use realistic financial dashboard layouts.
- Show data labels, units, dates and percentage formats.
- Provide contextual explanations for risk metrics.
- Maintain visual consistency across screens.
- Work on desktop, tablet and mobile.
- Include loading, empty, error and unavailable-data states.
- Provide accessible contrast and keyboard navigation.

## **9.2 Design system**

Before creating the screens, Antigravity must define:

- Color tokens.
- Typography scale.
- Spacing scale.
- Border and radius tokens.
- Table styling.
- Chart styling.
- Button variants.
- Form input styling.
- Navigation styling.
- Icon system.

Use a consistent icon library such as Lucide.

Do not randomly mix icon libraries.

## **9.3 Dashboard layout**

[Millennium Alpha Challenge](https://images.openai.com/static-rsc-4/Ll-at6UCRDaZIl5yOD5hCbJXcXV0r18iQlFX-0ZZyXNyJrgSEOe9PQL3QF78kraVTTrMxuRu73qEmzkTQpgkMEeC9T-ls8pGn6xuckZW8z3ATJNiHBTpobggnNxUzgHmRbfOQasNGAblB-ndriDpMl9S3FGVM-ukoFZJkhEt6Jg?purpose=inline)

[signal-sigma.com](https://www.signal-sigma.com/ma-challenge?utm_source=chatgpt.com)

The dashboard should contain:

**Top navigation**

- PortfolioLens logo.
- Selected portfolio name.
- Data freshness indicator.
- AI analyst access.

**Sidebar**

- Overview.
- Holdings.
- Risk Analytics.
- Stress Simulator.
- AI Analyst.

**Main content**

- Portfolio valuation.
- Return metrics.
- Performance history.
- Allocation breakdown.
- Holdings overview.
- Risk summary.

The main dashboard should prioritize useful information rather than decorative charts.

## **9.4 Holdings screen**

[Model Portfolio Holdings Matrix](https://images.openai.com/static-rsc-4/gSXxfClYxfd8-HRt380LXNDCiwAsVwRVDozi7Kbuzq1avr5s7i_EDGl3lbC-nY6I3jU9c3PZSIcxGJ1eXlooUcjugXl9pITEItJUupl09YYjZrSPPGBiPd_w3JfbPsQb4OHKGbCRjfNyuyf01Kv3nWAfcyLTTssBS6nSGvfZCio?purpose=inline)

[koyfin.com](https://www.koyfin.com/help/model-portfolio-holdings-matrix/?utm_source=chatgpt.com)

Use a professional financial table.

Columns:

- Company.
- Ticker.
- Shares.
- Average purchase price.
- Latest price.
- Market value.
- Unrealized P/L.
- Portfolio weight.

Provide add, edit and remove actions.

## **9.5 Risk analytics screen**

[STOq TERMINAL — Stock Research & Risk Analytics for Value Investors](https://images.openai.com/static-rsc-4/hY4IpSwHvHwB-3iC34PcNMWGJUVoYd7-jdIt-D_gZQFrMe6q6_ZWha2Gq1BrnceEO7F3g0Jn0os6DouaSXkkNJHXSDx1ekJTIF9zVxoefmkyQ9mTNyKRZocdWSbu2BeG10gRKDcHulVjbw5BUZoP-BlCiWA7feEwXmZnmjp-3l0?purpose=inline)

[stoqterminal.com](https://stoqterminal.com/?utm_source=chatgpt.com)

Include:

- Annualized volatility.
- Maximum drawdown.
- Sector allocation.
- Individual stock exposure.
- Correlation matrix.
- Metric definitions.

The correlation matrix should use a legible diverging scale and display values, not just decorative colored squares.

## **9.6 Stress simulator screen**

[Shravan Maharaj -- Software Developer](https://images.openai.com/static-rsc-4/fbgjZMOi5hWCM1creDEpakZxoyW-RMI2TapWZCaIVqtnt0c6sXKRbwZvLMQzpdzPtUIo5wbA3tNuHrwN5Y3QrUKOfV2_Ahn2gDMkAjaISgA7pBQF6XpCmiwSHRDtepaeS7qN8Hm2qEXKyR0-8hYlvFUkpmCcoe3QhA-VGG3gvmY?purpose=inline)

[shravanmaharaj.com](https://shravanmaharaj.com/?utm_source=chatgpt.com)

Include:

- Market-wide and individual-stock modes.
- Percentage input.
- Scenario presets.
- Original portfolio value.
- Estimated loss.
- Remaining portfolio value.
- Clear hypothetical-scenario label.

## **9.7 AI Analyst screen**

[OpenBB - The AI Workspace for Finance](https://images.openai.com/static-rsc-4/nqZEpiGyCO3jAT3YXr525rU810A-uP4_BgxZNAgAWRkAs8z5tLKbUWIgpsRomUG3NVjWRys7RGLFUEl9OCQ1-2CqXzGpXcWCuZ4G_OHCDF6evxhV6ZQtlDMXtc_SvgRVa-c6FEnXnYaBYFNXpBTNJYI_XvzJM_vraSHHKURvjJE?purpose=inline)

[openbb.co](https://www.openbb.co/?utm_source=chatgpt.com)

The AI interface should feel like part of a financial analytics product.

Include:

- Conversation area.
- Suggested questions.
- Clear tool-execution states.
- Structured financial responses.
- Relevant metric references.
- Error and loading states.

Avoid making this screen look like a generic ChatGPT clone.

# **10. API specification**

Antigravity must implement REST APIs with consistent response structures, validation and meaningful HTTP status codes.

| Method | Endpoint                       | Purpose                   |
| ------ | ------------------------------ | ------------------------- |
| GET    | `/api/health`                  | Application health        |
| GET    | `/api/stocks`                  | Supported stocks          |
| GET    | `/api/portfolio`               | Demo portfolio            |
| GET    | `/api/portfolio/summary`       | Portfolio overview        |
| GET    | `/api/portfolio/performance`   | Historical performance    |
| GET    | `/api/portfolio/holdings`      | List holdings             |
| POST   | `/api/portfolio/holdings`      | Add holding               |
| PUT    | `/api/portfolio/holdings/{id}` | Update holding            |
| DELETE | `/api/portfolio/holdings/{id}` | Remove holding            |
| GET    | `/api/analytics/risk`          | Risk calculations         |
| GET    | `/api/analytics/exposure`      | Stock and sector exposure |
| GET    | `/api/analytics/correlation`   | Correlation analysis      |
| POST   | `/api/analytics/stress-test`   | Stress simulation         |
| POST   | `/api/ai/chat`                 | AI conversation           |
| GET    | `/api/data/status`             | Data collection status    |
| POST   | `/api/data/collect`            | Initial/manual collection |

### **API implementation rules**

- Use Pydantic request and response schemas.
- Validate quantities and prices.
- Reject unsupported ticker symbols.
- Prevent invalid percentage inputs.
- Return consistent error responses.
- Add pagination only where genuinely necessary.
- Configure CORS for the frontend origin.
- Keep the DeepSeek integration server-side.
- Never expose database credentials through API responses.
- Provide meaningful API documentation through FastAPI's OpenAPI interface.

# **11. Implementation workflow for Antigravity**

This is the most important operational section.

Do not let Antigravity generate the entire application in one large operation.

It should work in the following sequence, completing and verifying each milestone before moving to the next.

## **Milestone 0 — Preparation**

Planning and environment

**Tasks**

- Inspect installed skills.
- Install missing trusted skills where possible.
- Review project requirements.
- Create architecture documentation.
- Confirm technology versions and API compatibility.
- Create the GitHub monorepo.
- Create frontend and backend environments.
- Create `.env.example` files.

**Completion criteria:** Project structure exists, development environments work, and architecture is documented.

## **Milestone 1 — Database and data collection**

Data engineering

**Tasks**

- Configure Neon.
- Create SQLAlchemy models.
- Configure Alembic.
- Create database migrations.
- Seed the 10-stock universe.
- Implement historical price collection.
- Implement data validation.
- Implement database upserts.
- Seed the demo portfolio.
- Collect historical data.
- Verify database records.

**Completion criteria:** All selected stocks have successfully collected data, or any unavailable symbols are documented and handled. The sample portfolio exists and its purchase prices are valid.

## **Milestone 2 — Financial analytics engine**

Financial engineering

**Tasks**

- Portfolio valuation.
- Invested capital.
- Unrealized P/L.
- Total and daily returns.
- Historical portfolio performance.
- Annualized volatility.
- Maximum drawdown.
- Stock exposure.
- Sector exposure.
- Correlation.
- Market-wide stress test.
- Individual-stock stress test.
- Financial calculation unit tests.

**Completion criteria:** All required calculations produce correct results for deterministic test cases.

## **Milestone 3 — Backend APIs**

Backend engineering

**Tasks**

- Implement portfolio APIs.
- Implement holdings CRUD.
- Implement analytics APIs.
- Implement stress-test API.
- Implement data-status API.
- Implement validation and exception handling.
- Test API endpoints.
- Verify database integration.

**Completion criteria:** All P0 backend endpoints return valid, tested responses.

## **Milestone 4 — UI design and frontend**

Product interface

**Tasks**

- Read and apply frontend design skills.
- Establish the design system.
- Create the main layout.
- Build dashboard.
- Build holdings screen.
- Build risk analytics.
- Build stress simulator.
- Integrate backend APIs.
- Add loading and error states.
- Verify responsive behavior.

**Completion criteria:** The dashboard displays actual data from the backend and all P0 user interactions work.

## **Milestone 5 — DeepSeek AI agent**

Required differentiator

**Tasks**

- Configure DeepSeek client.
- Implement system prompt.
- Define five tools.
- Implement tool schemas.
- Implement tool execution.
- Implement bounded agent loop.
- Add tool-result handling.
- Add conversation context.
- Add frontend chat.
- Test every tool.
- Test invalid and unavailable-data scenarios.

**Completion criteria:** The AI successfully answers financial questions by invoking the appropriate backend tools and explaining their actual results.

## **Milestone 6 — Integration and quality assurance**

Final verification

**Tasks**

- Test the complete user journey.
- Verify all financial calculations.
- Test database failure handling.
- Test DeepSeek failure handling.
- Verify data persistence.
- Fix frontend responsiveness.
- Remove console errors.
- Check security and environment files.
- Verify a fresh installation.
- Check README instructions.

**Completion criteria:** The complete application runs from a clean setup without relying on developer-specific local state.

## **Milestone 7 — Submission**

Delivery

**Tasks**

- Finalize README.
- Complete documentation.
- Capture screenshots.
- Record a short demo if possible.
- Verify public GitHub access.
- Review Git history.
- Send submission email.

**Completion criteria:** A reviewer can clone, configure, run, and understand the project.

## **11.1 Time allocation**

Given the short deadline, use these approximate effort limits:

| Milestone                 | Target effort |
| ------------------------- | ------------- |
| Preparation               | 30 minutes    |
| Database and collection   | 1.5–2 hours   |
| Analytics engine          | 2 hours       |
| Backend APIs              | 1–1.5 hours   |
| Frontend and UI           | 3–4 hours     |
| DeepSeek agent            | 1.5–2 hours   |
| Testing and documentation | 1.5–2 hours   |

These are targets, not guarantees. Antigravity should prioritize mandatory functionality and report blockers rather than silently skipping work.

# **12. Testing and acceptance criteria**

Antigravity must not mark the project complete until the following conditions are satisfied.

### **Data engineering**

- Historical data collected through the Python script.
- Data source documented.
- All selected ticker records validated.
- Database contains historical price observations.
- Duplicate prevention verified.
- Collection logs recorded.
- Sample holdings seeded.
- Data collection can be reproduced.

### **Financial analytics**

- Portfolio market value is correct.
- Invested capital is correct.
- Unrealized P/L is correct.
- Returns are correct.
- Annualized volatility is correct.
- Maximum drawdown is correct.
- Stock weights are calculated correctly.
- Sector allocations are correct.
- Stress-test outputs are correct.

### **AI agent**

- DeepSeek API connection works.
- At least five tools are registered.
- Tools are invoked correctly.
- Tool results are grounded in database calculations.
- Invalid tool arguments are handled.
- Iteration limit is implemented.
- API failures are handled.
- AI cannot execute arbitrary code or SQL.
- AI does not fabricate financial figures.

### **Frontend**

- Professional, non-generic design.
- Actual backend data displayed.
- Holdings CRUD works.
- Dashboard charts work.
- Risk analytics screen works.
- Stress simulator works.
- AI chat works.
- Loading/error/empty states work.
- Mobile layout is usable.

### **Delivery**

- Public repository.
- Meaningful commits.
- README completed.
- `.env.example` provided.
- No credentials committed.
- Fresh setup verified.
- Screenshots included.

# **13. GitHub and documentation requirements**

The repository must communicate the engineering process.

Antigravity should create meaningful commits throughout development.

Suggested commit sequence:

```
chore: initialize PortfolioLens monorepo
chore: configure frontend and backend environments
feat: add Neon PostgreSQL integration
feat: create database models and migrations
feat: implement historical market data collector
feat: seed sample stock universe and portfolio
feat: implement portfolio analytics engine
feat: add risk and exposure calculations
feat: implement stress testing
feat: add portfolio API endpoints
feat: build portfolio dashboard
feat: add holdings management
feat: implement risk analytics interface
feat: integrate DeepSeek tool calling
feat: build AI financial analyst interface
test: add financial calculation and API tests
docs: add architecture and data methodology
docs: complete project README
```

These are examples of commit messages, not a requirement to create empty commits. Each commit must contain the actual corresponding work.

### **Required documentation**

| File                            | Content                              |
| ------------------------------- | ------------------------------------ |
| `README.md`                     | Complete project overview and setup  |
| `docs/architecture.md`          | System architecture                  |
| `docs/data-methodology.md`      | Data collection and preparation      |
| `docs/financial-methodology.md` | Formulas and assumptions             |
| `docs/ai-agent.md`              | DeepSeek and tool-calling design     |
| `docs/agent-workflow.md`        | Skills and development process       |
| `CONTRIBUTING.md`               | Development and testing instructions |

# **14. Security and configuration**

Antigravity must create the following environment templates.

**Backend&#x20;**`.env.example`

```
DATABASE_URL=
DEEPSEEK_API_KEY=
DEEPSEEK_MODEL=
FRONTEND_ORIGIN=http://localhost:3000
```

**Frontend&#x20;**`.env.example`

```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

Security requirements:

- Keep actual credentials in local environment files.
- Add `.env` files to `.gitignore`.
- Never put DeepSeek credentials in `NEXT_PUBLIC_` variables.
- Never commit database credentials.
- Never include API keys in screenshots or recorded demos.
- Validate every tool argument.
- Restrict AI tool execution to approved functions.
- Avoid exposing internal exception traces to the frontend.
- Use HTTPS for deployed services.

Antigravity must not deploy or publish any external service using your credentials without your approval.

# **15. Final deliverables**

The finished project must contain:

**1. Public GitHub repository**

Source code, commit history, setup instructions and project documentation.

**2. Self-collected financial dataset**

Historical stock data stored in Neon with reproducible collection scripts.

**3. Working financial dashboard**

Portfolio, holdings, risk analytics and stress simulator.

**4. Working AI agent**

DeepSeek-powered assistant with five financial tools.

**5. Complete README and documentation**

Clear explanation of what the project does, how its data was built, and how to run it.

**6. Demo material**

Screenshots and, if time permits, a 1–2 minute demonstration video.

# **16. Master instruction for Antigravity**

This is the final execution instruction that should accompany the project blueprint above.

Copy this into Antigravity's planning mode after providing it with the complete blueprint.

# PortfolioLens — Autonomous Implementation Instructions

You are the lead software engineer, product designer, data engineer, and AI agent developer responsible for delivering PortfolioLens.

You must follow the complete PortfolioLens project blueprint provided to you. Treat it as the source of truth for product requirements, architecture, database design, financial methodology, UI/UX, AI agent behavior, and acceptance criteria.

## 1. Operating principles

- Work autonomously and systematically.
- Do not ask for confirmation for ordinary implementation decisions.
- Ask for approval only when an external action, credential access, irreversible operation, or paid service usage requires it.
- Do not skip mandatory requirements.
- Do not replace working functionality with mock data.
- Do not leave unfinished TODOs in mandatory features.
- Do not introduce unnecessary technologies or dependencies.
- Do not change the approved technology stack without a compelling technical reason.
- Do not compromise financial calculation accuracy for visual presentation.

## 2. Skills and tools

Before coding:

1. Inspect installed global and project-level skills.
2. Identify missing frontend design, Next.js, Python, FastAPI, PostgreSQL, financial analytics, AI agent, testing, and documentation capabilities.
3. Search trusted skill sources for missing capabilities.
4. Install suitable skills globally when supported and permitted.
5. Otherwise use project-level skills.
6. Read relevant skill instructions before implementation.
7. Verify the installed capabilities.
8. Document skills used in `docs/agent-workflow.md`.

Prioritize specialized frontend design skills. The application must look like professionally designed financial software, not a generic AI-generated dashboard.

Do not install untrusted packages or expose credentials to skill installers.

## 3. Fixed technology stack

- Monorepo: GitHub
- Frontend: Next.js, TypeScript, Tailwind CSS
- UI components: shadcn/ui where appropriate
- Charts: Recharts
- Backend: Python, FastAPI
- Database: Neon PostgreSQL
- ORM: SQLAlchemy
- Migrations: Alembic
- Financial data: yfinance
- Analytics: Pandas, NumPy
- LLM: DeepSeek API
- Agent: Native tool/function calling
- Testing: Pytest

## 4. Implementation sequence

Complete the following milestones in order:

1. Environment preparation, skill inspection, repository initialization and architecture.
2. Neon database integration, schema, migrations and sample data.
3. Historical market data collection, cleaning, validation and storage.
4. Financial analytics engine and calculation tests.
5. FastAPI endpoints and backend integration tests.
6. Professional Next.js dashboard and all required screens.
7. DeepSeek AI agent with five approved financial tools.
8. Frontend/backend integration and end-to-end verification.
9. README, documentation, screenshots and final repository cleanup.

Do not move forward with an incomplete milestone if it creates dependencies that could compromise later functionality.

## 5. Product requirements

Deliver a functional portfolio analytics platform containing:

- Portfolio overview.
- Holdings management.
- Historical performance.
- Stock and sector exposure.
- Volatility and maximum drawdown.
- Correlation analysis.
- Market-wide stress testing.
- Individual-stock stress testing.
- DeepSeek AI Financial Analyst.

Use the selected 10-company stock universe and a clearly labelled synthetic sample portfolio.

All financial calculations must be performed by Python, not by the frontend or LLM.

## 6. AI agent requirements

Implement five tools:

- get_portfolio_summary
- get_risk_metrics
- get_sector_exposure
- run_stress_test
- compare_holdings

The agent must use actual backend results, validate tool arguments, enforce a maximum iteration limit, and handle unavailable data and LLM errors.

Never allow arbitrary SQL, arbitrary code execution, fabricated financial values, or unsupported investment recommendations.

## 7. UI/UX requirements

Design a premium institutional fintech interface.

Use deliberate visual hierarchy, restrained colors, professional typography, precise data visualization, clean tables, and meaningful layouts.

Avoid generic AI-generated aesthetics, excessive gradients, repetitive cards, unnecessary glassmorphism, meaningless charts, and decorative elements without product value.

Study the reference direction and use frontend design skills before implementing the interface.

The finished UI must be responsive and include loading, empty, error, and unavailable-data states.

## 8. Quality assurance

After every milestone:

- Run the relevant tests.
- Inspect actual outputs.
- Verify database persistence.
- Fix discovered errors.
- Update documentation.
- Create meaningful Git commits.

Before final delivery, verify the complete application from a clean setup.

## 9. Deadline and prioritization

The submission deadline is November 30, 2026.

Prioritize in this order:

1. Correct data collection and database.
2. Accurate financial calculations.
3. Working backend.
4. Functional dashboard.
5. Working DeepSeek agent.
6. Testing and documentation.
7. Optional deployment and visual refinements.

Never sacrifice the mandatory functionality to implement optional features.

## 10. Final reporting

At the end, provide:

- Completed features.
- Implemented architecture.
- Skills used.
- Data collection summary.
- Financial calculations implemented.
- AI tools implemented and tested.
- Test results.
- Known limitations.
- Environment variables required.
- Exact local startup commands.
- GitHub repository link, if published with approval.
- Any remaining issues.

Do not claim a feature is complete unless it has actually been implemented and verified.

Your goal is to deliver a working, documented, testable PortfolioLens application that demonstrates real financial engineering, clean software development, self-collected data, and practical AI agent integration.

# **17. How I recommend you execute this in Antigravity**

Don't immediately ask Antigravity to build everything.

Use this sequence:

1. **Create a new Antigravity workspace**

   Create or open the `portfoliolens` project directory and connect it to the GitHub repository.
2. **Start in Planning mode**

   Provide the full project blueprint and master instructions. Ask it to inspect skills and prepare an implementation plan first.
3. **Review its implementation plan**

   Check that it has not omitted Neon, historical data collection, financial calculations, DeepSeek tool calling, or the UI design requirements.
4. **Approve implementation milestone by milestone**

   Let it complete and test each milestone rather than generating the entire codebase at once.
5. **Perform a final review**

   Verify that the dashboard, financial calculations, AI agent and documentation actually work.

## **My final recommendation**

There are three things I especially want Antigravity to get right:

1. **Data authenticity:** The stock prices must be collected through our own Python pipeline, and our sample portfolio must be independently constructed.
2. **AI functionality:** DeepSeek must actually call our financial tools. A chatbot that simply generates financial explanations is not sufficient.
3. **Product quality:** The interface should resemble a carefully designed financial research application, not a generic dashboard template.

One additional suggestion: ask Antigravity to produce a short architecture and financial methodology review before coding. This will catch incorrect assumptions before they become expensive to fix.

**Our target is not the largest project. It is a small, complete, technically sound financial product that the Cognify founder can run, explore, and understand.**