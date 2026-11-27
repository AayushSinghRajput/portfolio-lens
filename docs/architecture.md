# PortfolioLens System Architecture

## Overview

PortfolioLens is a single-user, demo-first equity portfolio analytics and risk intelligence platform built as a clean monorepo with a **Next.js (TypeScript)** frontend and a **FastAPI (Python 3.12)** modular monolithic backend backed by **Neon PostgreSQL**.

## High-Level Architecture

```
+-------------------------------------------------------------------+
|                        Next.js Frontend                           |
|  Overview | Holdings | Risk Analytics | Stress Sim | AI Analyst   |
|  (App Router, TypeScript, Tailwind CSS, Recharts, Lucide Icons)   |
+---------------------------------+---------------------------------+
                                  | HTTP/JSON (REST API)
                                  v
+-------------------------------------------------------------------+
|                        FastAPI Backend                            |
|                                                                   |
|  +-----------------------+    +--------------------------------+  |
|  |   API Routes Layer    |--->|   Pydantic Validation Layer    |  |
|  +-----------------------+    +--------------------------------+  |
|                                              |                    |
|                                              v                    |
|  +-------------------------------------------------------------+  |
|  |                       Service Layer                         |  |
|  |  - Portfolio Service  (CRUD, valuation, snapshot management)|  |
|  |  - Market Data Service (yfinance collector, quality checks) |  |
|  |  - Analytics Service  (returns, vol, drawdown, corr, stress)|  |
|  |  - AI Agent Service   (DeepSeek tool-calling orchestration) |  |
|  +-------------------------------------------------------------+  |
|                                              |                    |
|                                              v                    |
|  +-------------------------------------------------------------+  |
|  |                 Repository / SQLAlchemy 2.x                 |  |
|  +-------------------------------------------------------------+  |
+---------------------------------+---------------------------------+
                                  | Psycopg3 (SSL)
                                  v
+-------------------------------------------------------------------+
|                         Neon PostgreSQL                           |
|  stocks | historical_prices | portfolios | portfolio_holdings     |
|  portfolio_snapshots | data_ingestion_logs                        |
+-------------------------------------------------------------------+
```

## Core Architectural Principles

1. **Single Source of Financial Truth**: All portfolio valuations, returns, annualized volatility, maximum drawdown, correlations, and hypothetical stress tests are computed exclusively in Python (`pandas` / `numpy`) inside `backend/app/services/analytics/`. React components only format and render backend-computed payloads.
2. **Modular Monolith**: Clear separation between HTTP routing (`app/api/routes`), request/response validation (`app/schemas`), domain services (`app/services`), ORM models (`app/models`), and database session management (`app/db`).
3. **Database Integrity**: Neon PostgreSQL is the sole persistent store, managed via SQLAlchemy 2.x and Alembic migrations. No SQLite fallback is used for application data.
4. **Server-Side AI Boundaries**: The DeepSeek API key resides exclusively on the backend (`DEEPSEEK_API_KEY`). The AI agent invokes strictly validated, read-only analytical Python tools in a bounded loop and never executes arbitrary SQL or code.
5. **Graceful Degradation**: If DeepSeek is unavailable or unconfigured, all core portfolio, holdings, risk analytics, and stress-testing capabilities continue operating normally.

## Data Flow

1. **Market Data Ingestion**: `scripts/collect_market_data.py` (or `POST /api/data/collect`) fetches ~1 year of daily OHLCV + Adjusted Close data from Yahoo Finance via `yfinance`, validates records, normalizes dates/types, and upserts into `historical_prices`, logging each ticker run to `data_ingestion_logs`.
2. **Portfolio & Holdings**: Holdings belong to the demo portfolio (`portfolios` -> `portfolio_holdings`). Each holding references a curated universe stock (`stocks`).
3. **Analytical Queries**: Requests to `/api/portfolio/*` and `/api/analytics/*` load aligned `adjusted_close` price series from `historical_prices`, compute metrics deterministically in Python, and return typed JSON responses.
4. **AI Analyst**: `POST /api/ai/chat` sends conversation messages and five registered JSON tool schemas to DeepSeek (`https://api-docs.deepseek.com/`), executes validated tool calls against the same Python services, and returns structured responses alongside tool-execution metadata.
