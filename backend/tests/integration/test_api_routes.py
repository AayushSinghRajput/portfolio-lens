from __future__ import annotations

from datetime import date

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="module")
def client() -> TestClient:
    return TestClient(app)


def test_health_and_stocks_endpoints(client: TestClient) -> None:
    root = client.get("/")
    assert root.status_code == 200
    assert root.json()["status"] == "ok"

    root_head = client.head("/")
    assert root_head.status_code == 200

    health = client.get("/api/health")
    assert health.status_code == 200
    body = health.json()
    assert body["status"] == "ok"
    assert body["database"] == "connected"

    health_head = client.head("/api/health")
    assert health_head.status_code == 200

    stocks = client.get("/api/stocks")
    assert stocks.status_code == 200
    stock_list = stocks.json()
    assert len(stock_list) == 10
    assert {s["ticker"] for s in stock_list} >= {"AAPL", "MSFT", "NVDA", "JPM", "JNJ"}


def test_portfolio_summary_performance_and_analytics(client: TestClient) -> None:
    summary = client.get("/api/portfolio/summary")
    assert summary.status_code == 200
    s_data = summary.json()
    assert s_data["is_sample_data"] is True
    assert s_data["holdings_count"] >= 5
    assert s_data["total_market_value"] > 0

    perf = client.get("/api/portfolio/performance")
    assert perf.status_code == 200
    p_data = perf.json()
    assert p_data["aligned_observations"] > 200
    assert len(p_data["points"]) == p_data["aligned_observations"]

    risk = client.get("/api/analytics/risk")
    assert risk.status_code == 200
    r_data = risk.json()
    assert r_data["annualized_volatility_pct"] > 0
    assert r_data["max_drawdown_pct"] <= 0

    exp = client.get("/api/analytics/exposure")
    assert exp.status_code == 200
    assert len(exp.json()["sector_exposures"]) >= 3

    corr = client.get("/api/analytics/correlation")
    assert corr.status_code == 200
    assert len(corr.json()["tickers"]) >= 5


def test_stress_test_and_validation(client: TestClient) -> None:
    ok_res = client.post(
        "/api/analytics/stress-test",
        json={"scenario_type": "market_wide", "decline_pct": 10},
    )
    assert ok_res.status_code == 200
    data = ok_res.json()
    assert data["is_hypothetical"] is True
    assert data["portfolio_change_pct"] == -10.0

    bad_pct = client.post(
        "/api/analytics/stress-test",
        json={"scenario_type": "market_wide", "decline_pct": 120},
    )
    assert bad_pct.status_code == 422

    bad_ticker = client.post(
        "/api/analytics/stress-test",
        json={"scenario_type": "individual_stock", "decline_pct": 10, "ticker": "FAKE"},
    )
    assert bad_ticker.status_code == 400


def test_holdings_crud_roundtrip(client: TestClient) -> None:
    # Reject unsupported ticker
    invalid = client.post(
        "/api/portfolio/holdings",
        json={
            "ticker": "ZZZZ",
            "quantity": 5,
            "purchase_price": 100.0,
            "purchase_date": date(2026, 6, 1).isoformat(),
        },
    )
    assert invalid.status_code == 400

    # Create holding
    created = client.post(
        "/api/portfolio/holdings",
        json={
            "ticker": "KO",
            "quantity": 10,
            "purchase_price": 62.50,
            "purchase_date": date(2026, 6, 1).isoformat(),
        },
    )
    assert created.status_code == 201
    holding_id = created.json()["holding_id"]

    # Update holding
    updated = client.put(
        f"/api/portfolio/holdings/{holding_id}",
        json={
            "quantity": 12,
            "purchase_price": 63.00,
            "purchase_date": date(2026, 6, 1).isoformat(),
        },
    )
    assert updated.status_code == 200
    assert updated.json()["quantity"] == 12.0

    # Delete holding to leave sample portfolio intact
    deleted = client.delete(f"/api/portfolio/holdings/{holding_id}")
    assert deleted.status_code == 204


def test_data_status_and_csv_export(client: TestClient) -> None:
    status_res = client.get("/api/data/status")
    assert status_res.status_code == 200
    assert status_res.json()["total_stocks"] == 10
    assert status_res.json()["total_price_rows"] >= 2000

    export_res = client.get("/api/portfolio/export")
    assert export_res.status_code == 200
    assert "text/csv" in export_res.headers["content-type"]
