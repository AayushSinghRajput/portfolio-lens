# PortfolioLens

**Institutional Equity Portfolio Analytics, Risk Intelligence & AI Research Assistant**

PortfolioLens is a single-user, demo-first stock portfolio analytics platform built with a **Next.js (TypeScript)** frontend, a **FastAPI (Python 3.12)** analytical backend, **Neon PostgreSQL** persistence, self-collected **Yahoo Finance (`yfinance`)** daily market data, and a **DeepSeek** tool-calling AI Financial Research Assistant.

> [!NOTE]
> PortfolioLens tracks an illustrative sample portfolio constructed from a curated 10-stock US equity universe. All stress scenarios and historical reconstructions are analytical tools — not investment recommendations or forecasts.

---

## Key Features

- **Portfolio Overview (`/`)**: Real-time valuation against stored Yahoo Finance adjusted-close prices, invested capital, unrealized P/L, total & daily returns, interactive 1-year historical reconstruction chart (Value / Cumulative Return / Drawdown), sector allocation breakdown, and CSV export.
- **Holdings Management (`/holdings`)**: Full CRUD (`Add`, `Edit`, `Remove`) restricted to the curated 10-stock universe (`AAPL`, `MSFT`, `NVDA`, `GOOGL`, `AMZN`, `JPM`, `XOM`, `KO`, `WMT`, `JNJ`), including historical purchase-price lookup grounded in collected Yahoo Finance observations.
- **Risk & Diversification Analytics (`/analytics`)**: Annualized volatility ($\sigma_{\text{daily}} \times \sqrt{252}$), maximum drawdown with peak/trough dates, underwater drawdown curve, sector & stock exposure weights (HHI concentration index), and an interactive diverging pairwise correlation matrix.
- **Market Stress Simulator (`/simulator`)**: Hypothetical market-wide (`-5%`, `-10%`, `-20%`, or custom) and individual-stock shock simulations computed deterministically on the backend.
- **DeepSeek AI Financial Analyst (`/analyst`)**: Server-side OpenAI-compatible DeepSeek integration (`deepseek-flash`) with 5 validated read-only financial tools (`get_portfolio_summary`, `get_risk_metrics`, `get_sector_exposure`, `run_stress_test`, `compare_holdings`), bounded tool-execution loops, and transparent execution traces.
- **Market Data Status & Refresh**: Built-in ingestion audit logs (`data_ingestion_logs`) and one-click historical data refresh via `yfinance`.

---

## Architecture & Documentation

- [System Architecture](docs/architecture.md)
- [Data Collection & Engineering Methodology](docs/data-methodology.md)
- [Financial Analytics Methodology](docs/financial-methodology.md)
- [DeepSeek AI Agent Design](docs/ai-agent.md)
- [Agent Skills & Development Workflow](docs/agent-workflow.md)
- [Design System](DESIGN.md) & [Product Context](PRODUCT.md)
- [Contributing Guide](CONTRIBUTING.md)

---

## Technology Stack

| Layer | Technology |
| --- | --- |
| **Frontend** | Next.js 16 (App Router), TypeScript, Tailwind CSS v4, Recharts, Lucide Icons |
| **Backend** | Python 3.12, FastAPI, Pydantic v2, Uvicorn |
| **Analytics & Data** | Pandas, NumPy, Yahoo Finance (`yfinance`) |
| **Database & ORM** | Neon PostgreSQL, SQLAlchemy 2.x, Psycopg3, Alembic |
| **AI Agent** | DeepSeek API (`https://api.deepseek.com`), OpenAI Python SDK tool calling |
| **Testing** | Pytest, FastAPI TestClient, ESLint, TypeScript (`tsc`) |

---

## Quickstart (Fresh Setup)

### 1. Clone & Configure Environment Variables

```bash
git clone <your-repo-url> portfoliolens
cd portfoliolens
```

Create `backend/.env` from `backend/.env.example`:

```env
DATABASE_URL=postgresql+psycopg://USER:PASSWORD@HOST/DBNAME?sslmode=require
DEEPSEEK_API_KEY=your_deepseek_api_key
DEEPSEEK_MODEL=deepseek-flash
FRONTEND_ORIGIN=http://localhost:3000
```

Create `frontend/.env.local` from `frontend/.env.example`:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 2. Backend Setup, Database Migration & Data Collection

```bash
cd backend
uv venv .venv --python 3.12
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate

uv pip install -r requirements.txt

# Apply schema migrations to Neon PostgreSQL
alembic upgrade head

# Seed the 10-stock curated universe
python scripts/seed_stocks.py

# Collect ~1 year of daily historical market data from Yahoo Finance
python scripts/collect_market_data.py

# Seed the illustrative sample portfolio (grounded in collected historical prices)
python scripts/seed_portfolio.py

# Start FastAPI server
uvicorn app.main:app --reload --port 8000
```

API documentation is available at `http://localhost:8000/docs`.

### 3. Frontend Setup

```bash
cd frontend
pnpm install
pnpm dev
```

Open `http://localhost:3000` in your browser.

---

## Running Tests & Verification

```bash
# Backend unit and integration tests
cd backend
.venv\Scripts\python.exe -m pytest -v

# Frontend TypeScript, ESLint, and production build
cd frontend
pnpm exec tsc --noEmit
pnpm lint
pnpm build
```

---

## API Overview

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/api/health` | Health check (database & AI configuration status) |
| `GET` | `/api/stocks` | Curated 10-stock universe with latest prices |
| `GET` | `/api/stocks/{ticker}/grounded-price` | Lookup historical adjusted close for a date |
| `GET` | `/api/portfolio` | Active sample portfolio metadata |
| `GET` | `/api/portfolio/summary` | Portfolio valuation, returns, and risk summary |
| `GET` | `/api/portfolio/performance` | Historical daily valuation & drawdown time series |
| `GET/POST` | `/api/portfolio/holdings` | List or add portfolio holdings |
| `PUT/DELETE` | `/api/portfolio/holdings/{id}` | Update or remove a holding |
| `GET` | `/api/portfolio/export` | Export current portfolio valuation as CSV |
| `GET` | `/api/analytics/risk` | Annualized volatility, max drawdown & data completeness |
| `GET` | `/api/analytics/exposure` | Stock & sector weights and HHI concentration |
| `GET` | `/api/analytics/correlation` | Pairwise daily return correlation matrix |
| `POST` | `/api/analytics/stress-test` | Market-wide or single-stock hypothetical stress test |
| `POST` | `/api/ai/chat` | DeepSeek AI Financial Analyst with tool calling |
| `GET/POST` | `/api/data/status`, `/api/data/collect` | Ingestion status logs & manual Yahoo Finance refresh |

---

## License

MIT License — see [LICENSE](LICENSE).
