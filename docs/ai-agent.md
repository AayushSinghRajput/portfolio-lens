# PortfolioLens AI Agent Architecture (`DeepSeek`)

## 1. Provider & Model Configuration

- **LLM Provider**: DeepSeek (`https://api.deepseek.com`)
- **Default Model Identifier**: `deepseek-flash` (verified against `https://api-docs.deepseek.com/` for DeepSeek-V4.1-Flash, configurable via `DEEPSEEK_MODEL`)
- **SDK / Interface**: Official OpenAI-compatible Python SDK (`openai.OpenAI`) pointed at `base_url="https://api.deepseek.com"` with `DEEPSEEK_API_KEY` stored strictly server-side in `backend/.env`.

## 2. Registered Analytical Tools

The agent exposes exactly **five approved, read-only/analytical Python tools** defined in `backend/app/services/ai_agent/tools.py`:

| Tool Name | Purpose | Validated Inputs |
| --- | --- | --- |
| `get_portfolio_summary` | Returns portfolio value, invested capital, unrealized P/L, total return %, and holding breakdown | `portfolio_id` (optional int) |
| `get_risk_metrics` | Returns annualized volatility (`√252`), maximum drawdown, peak/trough dates, observation window, and data completeness | `portfolio_id` (optional int) |
| `get_sector_exposure` | Returns sector names, sector weights, largest sector, top holding, and concentration observations | `portfolio_id` (optional int) |
| `run_stress_test` | Executes a hypothetical market-wide or single-stock decline simulation | `portfolio_id`, `scenario_type`, optional `ticker`, `decline_percentage` `(0, 100]` |
| `compare_holdings` | Compares two supported stocks on historical return, volatility, max drawdown, portfolio weight, and correlation | `portfolio_id`, `ticker_a`, `ticker_b` (from 10-stock universe) |

## 3. Tool-Calling Lifecycle

1. User prompt and conversation history arrive at `POST /api/ai/chat` (validated by `AIChatRequest`).
2. `run_ai_chat()` prepends the system prompt (`PortfolioLens AI — Financial Research Assistant`) and passes `TOOL_DEFINITIONS` to DeepSeek.
3. If DeepSeek returns `tool_calls`, each tool name is checked against the `APPROVED_TOOL_HANDLERS` allowlist and arguments are parsed via strict Pydantic models.
4. Approved Python services execute against Neon PostgreSQL and return deterministic JSON outputs.
5. Tool results and execution traces are appended to the conversation context until DeepSeek produces a final explanation or reaches `MAX_TOOL_ITERATIONS = 5`.
6. The backend returns the final narrative, `tools_invoked` traces, `iterations_used`, `model`, and an informational disclaimer.

## 4. Prompt Strategy & Safety Boundaries

- **Grounded Calculations**: System instructions mandate invoking tools for any factual portfolio figures, risk statistics, or stress tests—never guessing or extrapolating.
- **No Arbitrary Execution**: No SQL generation, no `eval`/`exec`, no filesystem or environment variable access from model-generated arguments.
- **Schema Validation**: Tickers are restricted to the 10-stock universe (`SUPPORTED_TICKERS`), and decline percentages are bounded to `(0, 100]`.
- **Financial Compliance Guardrails**: The agent never claims hypothetical scenarios are forecasts and never recommends buying or selling securities.

## 5. Error Handling & Graceful Degradation

- Missing `DEEPSEEK_API_KEY` or upstream DeepSeek API failures raise `AIAgentUnavailableError`, returning HTTP `503` with a clear user-facing explanation.
- All portfolio overview, holdings CRUD, risk analytics, correlation, and stress-testing features operate independently without requiring the LLM.

## 6. Limitations

- Tool execution is bounded to 5 iterations per turn to prevent runaway loops.
- Analytical depth is scoped to the active demo portfolio and the curated 10-stock universe stored in Neon PostgreSQL.
