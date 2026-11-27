# Contributing to PortfolioLens

Thank you for your interest in contributing to PortfolioLens.

## Prerequisites

- **Python 3.12+** (managed via `uv` or standard `venv`)
- **Node.js 22+** and **pnpm** / **npm**
- **Neon PostgreSQL** database instance
- **DeepSeek API Key** (required only for the AI Analyst feature; all core analytics work without it)

## Local Development Setup

### 1. Backend

```bash
cd backend
uv venv .venv --python 3.12
# Windows PowerShell:
.venv\Scripts\Activate.ps1
uv pip install -r requirements.txt
cp .env.example .env
# Populate DATABASE_URL and DEEPSEEK_API_KEY in backend/.env
alembic upgrade head
python scripts/seed_stocks.py
python scripts/collect_market_data.py
python scripts/seed_portfolio.py
uvicorn app.main:app --reload --port 8000
```

### 2. Frontend

```bash
cd frontend
pnpm install
cp .env.example .env.local
pnpm dev
```

## Running Tests

### Backend Unit & Integration Tests

```bash
cd backend
.venv\Scripts\python.exe -m pytest -v
```

### Frontend Typecheck & Lint

```bash
cd frontend
pnpm lint
npx tsc --noEmit
```

## Coding Standards

- Keep all financial calculations in `backend/app/services/analytics/` using Python, NumPy, and Pandas. Never compute financial metrics in React components or rely on the LLM for arithmetic.
- Preserve strict Pydantic request/response schemas and typed TypeScript API contracts.
- Never commit `.env` files, API keys, or database credentials.
- Run tests and lint checks before opening a pull request.
