---
title: PortfolioLens API
emoji: 📊
colorFrom: teal
colorTo: slate
sdk: docker
app_port: 7860
---

# PortfolioLens Backend API

FastAPI analytical backend for PortfolioLens, powered by Pandas, NumPy, Yahoo Finance (`yfinance`), Neon PostgreSQL, and DeepSeek tool calling.

## Required Space Secrets (Hugging Face Settings → Variables and secrets)

- `DATABASE_URL`: Neon PostgreSQL connection string (`postgresql+psycopg://...`)
- `DEEPSEEK_API_KEY`: DeepSeek API key
- `DEEPSEEK_MODEL`: `deepseek-flash`
- `FRONTEND_ORIGIN`: `https://portfolio-lens.singhrajputaayush36.workers.dev,http://localhost:3000`
