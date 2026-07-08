"""
Full pipeline: fetch (live API) -> transform -> analyze.
Requires internet access to hit the real CoinGecko API.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

import fetch_api
import transform
import analysis

def main():
    print(">>> Fetching live market data from CoinGecko...")
    coins = fetch_api.fetch_market_data(n_pages=3)
    raw_path = fetch_api.save_raw(coins)
    print(f"Saved {len(coins)} coins to {raw_path}")

    print("\n>>> Transforming...")
    raw = transform.load_latest_raw()
    df = transform.transform(raw)
    processed_path = transform.save_processed(df)
    print(f"Saved cleaned data to {processed_path}")

    print("\n>>> Analysis")
    print("\nTop 5 gainers (24h):")
    print(analysis.top_gainers(df).to_string(index=False))
    print("\nTop 5 losers (24h):")
    print(analysis.top_losers(df).to_string(index=False))
    conc = analysis.market_concentration(df, top_n=10)
    print(f"\nTop 10 coins hold {conc}% of total market cap")

if __name__ == "__main__":
    main()
