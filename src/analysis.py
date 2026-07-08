"""Analysis on the cleaned market data — top movers, market concentration."""
import pandas as pd


def load(path: str = "data/processed/market_data.csv") -> pd.DataFrame:
    return pd.read_csv(path)


def top_gainers(df: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    return df.nlargest(n, "price_change_pct_24h")[["name", "symbol", "price_change_pct_24h", "price_usd"]]


def top_losers(df: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    return df.nsmallest(n, "price_change_pct_24h")[["name", "symbol", "price_change_pct_24h", "price_usd"]]


def market_concentration(df: pd.DataFrame, top_n: int = 10) -> float:
    """% of total market cap held by the top N coins."""
    total = df["market_cap_usd"].sum()
    top = df.nsmallest(top_n, "market_cap_rank")["market_cap_usd"].sum()
    return round(100 * top / total, 1)


def distance_from_ath(df: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    """Coins currently furthest below their all-time high (potential value plays or dead cats)."""
    return df.nsmallest(n, "pct_below_ath")[["name", "symbol", "pct_below_ath", "all_time_high_usd", "price_usd"]]


if __name__ == "__main__":
    df = load()

    print(f"Loaded {len(df)} coins\n")

    print("=== TOP 5 GAINERS (24h) ===")
    print(top_gainers(df).to_string(index=False))

    print("\n=== TOP 5 LOSERS (24h) ===")
    print(top_losers(df).to_string(index=False))

    conc = market_concentration(df, top_n=10)
    print(f"\n=== MARKET CONCENTRATION ===\nTop 10 coins hold {conc}% of total market cap in this sample")

    print("\n=== FURTHEST BELOW ALL-TIME HIGH ===")
    print(distance_from_ath(df).to_string(index=False))
