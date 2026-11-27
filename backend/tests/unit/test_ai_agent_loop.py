from __future__ import annotations

import json
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from app.schemas.ai import AIChatRequest, ChatMessageInput
from app.services.ai_agent.agent import AIAgentUnavailableError, MAX_TOOL_ITERATIONS, run_ai_chat


def test_ai_chat_missing_key_raises_unavailable(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DEEPSEEK_API_KEY", "")
    from app.core.config import get_settings

    get_settings.cache_clear()
    try:
        req = AIChatRequest(messages=[ChatMessageInput(role="user", content="How is my portfolio?")])
        with pytest.raises(AIAgentUnavailableError, match="DeepSeek API key is not configured"):
            run_ai_chat(MagicMock(), req)
    finally:
        get_settings.cache_clear()


def test_ai_chat_executes_tool_call_and_returns_trace(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DEEPSEEK_API_KEY", "test-key")
    monkeypatch.setenv("DEEPSEEK_MODEL", "deepseek-flash")
    from app.core.config import get_settings

    get_settings.cache_clear()
    try:
        tool_call = SimpleNamespace(
            id="call_1",
            function=SimpleNamespace(name="get_portfolio_summary", arguments="{}"),
        )
        first_resp = SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content="", tool_calls=[tool_call]))]
        )
        second_resp = SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content="Your sample portfolio is valued at $25,262.14.",
                        tool_calls=[],
                    )
                )
            ]
        )

        mock_client = MagicMock()
        mock_client.chat.completions.create.side_effect = [first_resp, second_resp]

        with (
            patch("app.services.ai_agent.agent.OpenAI", return_value=mock_client),
            patch(
                "app.services.ai_agent.agent.execute_approved_tool",
                return_value=(
                    True,
                    {
                        "portfolio_value": 25262.14,
                        "total_return_pct": 4.89,
                        "holdings_count": 5,
                    },
                ),
            ) as mock_exec,
        ):
            req = AIChatRequest(
                messages=[ChatMessageInput(role="user", content="How is my portfolio performing?")]
            )
            res = run_ai_chat(MagicMock(), req)

        assert res.iterations_used == 2
        assert len(res.tools_invoked) == 1
        assert res.tools_invoked[0].tool_name == "get_portfolio_summary"
        assert res.tools_invoked[0].status == "success"
        assert "25,262.14" in res.reply
        mock_exec.assert_called_once()
    finally:
        get_settings.cache_clear()


def test_ai_chat_enforces_max_iterations(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DEEPSEEK_API_KEY", "test-key")
    from app.core.config import get_settings

    get_settings.cache_clear()
    try:
        looping_call = SimpleNamespace(
            id="call_loop",
            function=SimpleNamespace(
                name="get_risk_metrics",
                arguments=json.dumps({}),
            ),
        )
        infinite_resp = SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content="", tool_calls=[looping_call]))]
        )

        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = infinite_resp

        with (
            patch("app.services.ai_agent.agent.OpenAI", return_value=mock_client),
            patch(
                "app.services.ai_agent.agent.execute_approved_tool",
                return_value=(True, {"annualized_volatility_pct": 16.12, "max_drawdown_pct": -12.5}),
            ),
        ):
            req = AIChatRequest(messages=[ChatMessageInput(role="user", content="Loop test")])
            with pytest.raises(AIAgentUnavailableError, match="maximum tool-call iteration limit"):
                run_ai_chat(MagicMock(), req)

        assert mock_client.chat.completions.create.call_count == MAX_TOOL_ITERATIONS
    finally:
        get_settings.cache_clear()
