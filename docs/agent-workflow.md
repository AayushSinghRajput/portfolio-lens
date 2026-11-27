# Agent Skills & Development Workflow

This document records the agent skills inspected, verified, and applied during the autonomous engineering of PortfolioLens, as well as the milestone execution workflow.

## Inspected & Applied Skills

| Skill / Tool | Source | Purpose in PortfolioLens |
| --- | --- | --- |
| `impeccable` | Installed plugin (`frontend-design-suite`) | Enforced institutional fintech design discipline, anti-slop rules (no cliché gradients, no nested card soup, calibrated radii/typography, tabular numerals, WCAG contrast, complete interactive/loading/empty/error states). |
| `watermelon-ui` & Watermelon MCP | Installed plugin (`frontend-design-suite`) | Reference and catalog discovery for accessible React + Tailwind + Radix primitives. |
| `mobbin` & `best-practices` | Installed plugin (`frontend-design-suite`, `mobbin`) | Pattern benchmarking guidelines for structured financial tables, filters, and data-dense layouts. |
| `Frontend Design & Craft Rules` | Workspace/User `AGENTS.md` | Enforced strict 4pt/8pt spacing rhythm, semantic HTML, keyboard focus-visible rings, and restrained institutional visual tokens. |

## Missing Capability Check

- Queried the Agent Marketplace for Python/FastAPI, PostgreSQL/Neon, and DeepSeek skills; no external marketplace extensions were required beyond the installed `frontend-design-suite` and `mobbin` skills plus official DeepSeek API documentation (`https://api-docs.deepseek.com/`) verified via web search.

## Milestone Workflow

1. **Milestone 0 — Preparation**: Initialized Git monorepo, environment templates, Python 3.12 (`uv`) backend, Next.js + TypeScript + Tailwind frontend, and initial docs.
2. **Milestone 1 — Database & Data Collection**: SQLAlchemy 2.x models, Alembic migrations on Neon PostgreSQL, 10-stock universe seeding, Yahoo Finance (`yfinance`) collector with validation & upserts, and grounded sample portfolio seeding.
3. **Milestone 2 — Financial Analytics Engine**: Pure-Python (`pandas`, `numpy`) calculations for valuation, returns, annualized volatility (`sqrt(252)`), maximum drawdown, stock/sector exposure, correlation matrix, and market/single-stock stress testing, backed by unit tests.
4. **Milestone 3 — Backend APIs**: FastAPI routes, Pydantic v2 schemas, CORS, error handling, and integration tests.
5. **Milestone 4 — Frontend & Institutional UI**: Design system tokens (`IBM Plex Sans` + `IBM Plex Mono`), App Router screens (Overview, Holdings, Risk Analytics, Stress Simulator, AI Analyst), Recharts visualizations, and full CRUD/error/loading states.
6. **Milestone 5 — DeepSeek AI Agent**: OpenAI-compatible DeepSeek integration (`deepseek-flash` verified against `api-docs.deepseek.com`), 5 validated tools, bounded iteration loop, safety guards, and tool-trace UI.
7. **Milestone 6 & 7 — QA & Delivery**: End-to-end verification, screenshots, documentation review, and clean Git commit history.
