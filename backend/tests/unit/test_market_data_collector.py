from datetime import date
from decimal import Decimal

import pandas as pd
import pytest

from app.services.market_data.collector import normalize_yfinance_frame


def test_normalize_yfinance_frame_cleans_duplicates_and_nans() -> None:
    index = pd.to_datetime(["2026-01-02", "2026-01-02", "2026-01-05", "2026-01-06"])
    df = pd.DataFrame(
        {
            "Open": [100.0, 100.0, 102.0, 103.0],
            "High": [102.0, 102.0, 104.0, 105.0],
            "Low": [99.0, 99.0, 101.0, 102.0],
            "Close": [101.5, 101.5, float("nan"), 104.25],
            "Adj Close": [101.0, 101.0, 103.0, 104.0],
            "Volume": [1_000_000, 1_000_000, 900_000, 1_200_000],
        },
        index=index,
    )
    df.index.name = "Date"

    rows = normalize_yfinance_frame(df, "AAPL")
    assert len(rows) == 2
    assert rows[0]["price_date"] == date(2026, 1, 2)
    assert rows[0]["close_price"] == Decimal("101.5000")
    assert rows[0]["adjusted_close"] == Decimal("101.0000")
    assert rows[1]["price_date"] == date(2026, 1, 6)
    assert rows[1]["volume"] == 1_200_000


def test_normalize_yfinance_frame_rejects_empty_or_non_positive() -> None:
    empty_df = pd.DataFrame()
    with pytest.raises(ValueError, match="Empty historical dataset"):
        normalize_yfinance_frame(empty_df, "AAPL")

    zero_df = pd.DataFrame(
        {
            "Open": [0.0],
            "High": [0.0],
            "Low": [0.0],
            "Close": [0.0],
            "Adj Close": [0.0],
            "Volume": [0],
        },
        index=pd.to_datetime(["2026-01-02"]),
    )
    zero_df.index.name = "Date"
    with pytest.raises(ValueError, match="No valid positive price observations"):
        normalize_yfinance_frame(zero_df, "AAPL")
