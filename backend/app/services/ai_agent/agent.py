from __future__ import annotations

import json
import logging
from typing import Any

from openai import OpenAI
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.schemas.ai import AIChatRequest, AIChatResponse, ToolExecutionTrace
from app.services.ai_agent.tools import TOOL_DEFINITIONS, execute_approved_tool

logger = logging.getLogger(__name__)

MAX_TOOL_ITERATIONS = 5

SYSTEM_PROMPT = """You are PortfolioLens AI — Financial Research Assistant.
You help beginner and intermediate investors understand portfolio performance, diversification, risk metrics, and hypothetical stress scenarios using verified backend calculations.

Strict Rules:
1. ALWAYS invoke the provided financial tools when answering questions about portfolio values, returns, risk metrics, sector exposures, stress tests, or stock comparisons. Never estimate or fabricate numbers.
2. Never claim hypothetical stress tests or historical reconstructions are forecasts of future returns.
3. Never provide personalized investment advice or buy/sell/hold recommendations. Frame insights objectively and educationally.
4. Clearly state when requested data is unavailable or if a ticker is not in the portfolio or curated 10-stock universe.
5. Format every response cleanly and concisely:
   - Start with a brief 1-line title (`### ...`) and a compact Markdown key-metrics table when reporting figures.
   - Follow with 2-4 crisp bullet points explaining what the figures mean in plain language.
   - Note key assumptions or hypothetical limitations briefly in 1 short sentence (do not repeat long legal boilerplate).
   - Present numbers accurately with units ($, %, dates) matching the tool outputs."""


class AIAgentUnavailableError(RuntimeError):
    """Raised when DeepSeek is unconfigured or fails to respond."""


def _summarize_tool_output(tool_name: str, ok: bool, payload: dict[str, Any]) -> str:
    if not ok:
        return str(payload.get("error", "Tool validation error"))
    if tool_name == "get_portfolio_summary":
        return (
            f"MV ${payload.get('portfolio_value', 0):,.2f} | "
            f"Return {payload.get('total_return_pct', 0):.2f}% | "
            f"{payload.get('holdings_count', 0)} holdings"
        )
    if tool_name == "get_risk_metrics":
        return (
            f"Vol {payload.get('annualized_volatility_pct')}% | "
            f"MaxDD {payload.get('max_drawdown_pct')}%"
        )
    if tool_name == "get_sector_exposure":
        largest = payload.get("largest_sector") or {}
        return f"Largest sector: {largest.get('sector', 'N/A')} ({largest.get('weight_pct', 0)}%)"
    if tool_name == "run_stress_test":
        return (
            f"Hypothetical {payload.get('decline_pct')}% shock -> "
            f"Est. loss ${payload.get('estimated_loss', 0):,.2f}"
        )
    if tool_name == "compare_holdings":
        return f"Pairwise correlation: {payload.get('pairwise_return_correlation')}"
    return "Completed"


def run_ai_chat(db: Session, request: AIChatRequest) -> AIChatResponse:
    settings = get_settings()
    api_key = settings.DEEPSEEK_API_KEY.strip()
    if not api_key:
        raise AIAgentUnavailableError(
            "DeepSeek API key is not configured on the server. Set DEEPSEEK_API_KEY in backend/.env to enable PortfolioLens AI."
        )

    client = OpenAI(
        api_key=api_key,
        base_url=settings.DEEPSEEK_BASE_URL,
        timeout=35.0,
    )

    context_prefix = ""
    if request.portfolio_id is not None:
        context_prefix = f"Active portfolio_id={request.portfolio_id}. Pass portfolio_id={request.portfolio_id} to tools when applicable.\n\n"

    messages: list[dict[str, Any]] = [{"role": "system", "content": SYSTEM_PROMPT + ("\n" + context_prefix if context_prefix else "")}]
    for msg in request.messages:
        messages.append({"role": msg.role, "content": msg.content})

    traces: list[ToolExecutionTrace] = []
    iterations = 0
    model_name = settings.DEEPSEEK_MODEL.strip() or "deepseek-flash"

    extra_body: dict[str, Any] | None = None
    if "flash" in model_name or "v4" in model_name:
        extra_body = {"thinking": {"type": "disabled"}}

    while iterations < MAX_TOOL_ITERATIONS:
        iterations += 1
        try:
            kwargs: dict[str, Any] = {
                "model": model_name,
                "messages": messages,
                "tools": TOOL_DEFINITIONS,
                "tool_choice": "auto",
                "temperature": 0.2,
            }
            if extra_body is not None:
                kwargs["extra_body"] = extra_body

            response = client.chat.completions.create(**kwargs)
        except Exception as exc:  # noqa: BLE001
            logger.exception("DeepSeek API call failed")
            raise AIAgentUnavailableError(
                f"PortfolioLens AI could not reach DeepSeek ({type(exc).__name__}). Core portfolio analytics remain available."
            ) from exc

        choice = response.choices[0]
        assistant_msg = choice.message
        tool_calls = getattr(assistant_msg, "tool_calls", None) or []

        if not tool_calls:
            final_text = (assistant_msg.content or "").strip()
            if not final_text:
                final_text = "I was unable to formulate an answer from the available portfolio data."
            return AIChatResponse(
                reply=final_text,
                model=model_name,
                iterations_used=iterations,
                tools_invoked=traces,
                disclaimer=(
                    "Informational analytics summary only — not financial advice or a recommendation to buy or sell securities."
                ),
            )

        messages.append(
            {
                "role": "assistant",
                "content": assistant_msg.content or "",
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments or "{}",
                        },
                    }
                    for tc in tool_calls
                ],
            }
        )

        for tc in tool_calls:
            raw_args = tc.function.arguments or "{}"
            try:
                parsed_args = json.loads(raw_args)
                if not isinstance(parsed_args, dict):
                    parsed_args = {}
            except json.JSONDecodeError:
                parsed_args = {}

            ok, output = execute_approved_tool(db, tc.function.name, parsed_args)
            traces.append(
                ToolExecutionTrace(
                    tool_name=tc.function.name,
                    arguments=parsed_args,
                    status="success" if ok else "error",
                    summary=_summarize_tool_output(tc.function.name, ok, output),
                )
            )
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": json.dumps(output),
                }
            )

    raise AIAgentUnavailableError(
        f"PortfolioLens AI reached the maximum tool-call iteration limit ({MAX_TOOL_ITERATIONS}) without a final response."
    )
