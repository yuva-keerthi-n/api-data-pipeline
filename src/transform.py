"""Transforms raw CoinGecko JSON into a clean, analysis-ready DataFrame/CSV."""
import json
import pandas as pd
import glob
import os


KEEP_COLUMNS = {
    "id": "coin_id",
    "symbol": "symbol",
    "name": "name",
    "current_price": "price_usd",
    "market_cap": "market_cap_usd",
    "market_cap_rank": "market_cap_rank",
    "total_volume": "volume_24h_usd",
    "price_change_percentage_24h": "price_change_pct_24h",
    "circulating_supply": "circulating_supply",
    "ath": "all_time_high_usd",
    "ath_change_percentage": "pct_below_ath",
}


def load_latest_raw(raw_dir: str = "data/raw") -> list:
    files = sorted(glob.glob(os.path.join(raw_dir, "market_data_*.json")))
    if not files:
        raise FileNotFoundError(f"No raw market_data_*.json files found in {raw_dir}")
    with open(files[-1]) as f:
        return json.load(f)


def transform(raw: list) -> pd.DataFrame:
    df = pd.DataFrame(raw)

    missing = [c for c in KEEP_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"API response missing expected fields: {missing}")

    df = df[list(KEEP_COLUMNS.keys())].rename(columns=KEEP_COLUMNS)

    # basic data quality checks — fail loudly rather than silently pass bad data downstream
    before = len(df)
    df = df.dropna(subset=["price_usd", "market_cap_usd"])
    dropped = before - len(df)
    if dropped:
        print(f"Dropped {dropped} rows with missing price/market cap")

    df = df.drop_duplicates(subset="coin_id")
    df["symbol"] = df["symbol"].str.upper()
    df["market_cap_rank"] = df["market_cap_rank"].astype("Int64")

    return df.sort_values("market_cap_rank").reset_index(drop=True)


def save_processed(df: pd.DataFrame, out_path: str = "data/processed/market_data.csv") -> str:
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    df.to_csv(out_path, index=False)
    return out_path


if __name__ == "__main__":
    raw = load_latest_raw()
    df = transform(raw)
    path = save_processed(df)
    print(f"Transformed {len(df)} coins -> {path}")
