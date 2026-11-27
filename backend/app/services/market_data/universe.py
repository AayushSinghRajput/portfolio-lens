from dataclasses import dataclass


@dataclass(frozen=True)
class StockSeed:
    ticker: str
    company_name: str
    sector: str
    industry: str
    exchange: str
    currency: str = "USD"


CURATED_UNIVERSE: tuple[StockSeed, ...] = (
    StockSeed("AAPL", "Apple Inc.", "Technology", "Consumer Electronics", "NASDAQ"),
    StockSeed("MSFT", "Microsoft Corporation", "Technology", "Software - Infrastructure", "NASDAQ"),
    StockSeed("NVDA", "NVIDIA Corporation", "Technology", "Semiconductors", "NASDAQ"),
    StockSeed("GOOGL", "Alphabet Inc.", "Communication Services", "Internet Content & Information", "NASDAQ"),
    StockSeed("AMZN", "Amazon.com, Inc.", "Consumer Discretionary", "Internet Retail", "NASDAQ"),
    StockSeed("JPM", "JPMorgan Chase & Co.", "Financials", "Banks - Diversified", "NYSE"),
    StockSeed("XOM", "Exxon Mobil Corporation", "Energy", "Oil & Gas Integrated", "NYSE"),
    StockSeed("KO", "The Coca-Cola Company", "Consumer Staples", "Beverages - Non-Alcoholic", "NYSE"),
    StockSeed("WMT", "Walmart Inc.", "Consumer Staples", "Discount Stores", "NYSE"),
    StockSeed("JNJ", "Johnson & Johnson", "Healthcare", "Drug Manufacturers - General", "NYSE"),
)

SUPPORTED_TICKERS: frozenset[str] = frozenset(item.ticker for item in CURATED_UNIVERSE)

SAMPLE_PORTFOLIO_NAME = "Core US Equity Sample"
SAMPLE_PORTFOLIO_DESCRIPTION = (
    "Illustrative 5-stock equity portfolio constructed from the curated 10-stock US large-cap universe. "
    "Purchase prices are grounded in collected Yahoo Finance historical prices."
)

# Quantities and approximate lookback offsets (days back from latest collected price)
SAMPLE_HOLDINGS_SPEC: tuple[tuple[str, str, int], ...] = (
    ("AAPL", "18.000000", 180),
    ("MSFT", "10.000000", 180),
    ("NVDA", "25.000000", 120),
    ("JPM", "15.000000", 210),
    ("JNJ", "20.000000", 210),
)
