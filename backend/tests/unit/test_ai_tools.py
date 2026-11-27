from __future__ import annotations

from unittest.mock import MagicMock

from app.services.ai_agent.tools import APPROVED_TOOL_HANDLERS, TOOL_DEFINITIONS, execute_approved_tool


def test_five_approved_tools_registered() -> None:
    expected = {
        "get_portfolio_summary",
        "get_risk_metrics",
        "get_sector_exposure",
        "run_stress_test",
        "compare_holdings",
    }
    schema_names = {t["function"]["name"] for t in TOOL_DEFINITIONS}
    assert schema_names == expected
    assert set(APPROVED_TOOL_HANDLERS.keys()) == expected


def test_unapproved_and_invalid_tool_arguments_rejected() -> None:
    db = MagicMock()
    ok, res = execute_approved_tool(db, "execute_sql", {"query": "SELECT * FROM stocks"})
    assert ok is False
    assert "not approved" in res["error"]

    ok_bad_ticker, res_bad_ticker = execute_approved_tool(
        db,
        "compare_holdings",
        {"ticker_a": "INVALID", "ticker_b": "AAPL"},
    )
    assert ok_bad_ticker is False
    assert "not supported" in res_bad_ticker["error"]

    ok_bad_pct, res_bad_pct = execute_approved_tool(
        db,
        "run_stress_test",
        {"scenario_type": "market_wide", "decline_percentage": 150},
    )
    assert ok_bad_pct is False
    assert "error" in res_bad_pct
