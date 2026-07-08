"""
Generates a realistic mock of a CoinGecko /coins/markets API response, matching
the real schema exactly. Used to test and demonstrate the transform/analysis
pipeline in this sandbox, which has no internet access to call the live API.

In a real environment with network access, src/fetch_api.py calls the live
endpoint directly and this fixture isn't needed — see README for the live run.
"""
import json
import os
import numpy as np

np.random.seed(3)

COINS = [
    ("bitcoin", "btc", "Bitcoin", 68000, 1),
    ("ethereum", "eth", "Ethereum", 3600, 2),
    ("tether", "usdt", "Tether", 1.0, 3),
    ("binancecoin", "bnb", "BNB", 590, 4),
    ("solana", "sol", "Solana", 145, 5),
    ("usd-coin", "usdc", "USDC", 1.0, 6),
    ("ripple", "xrp", "XRP", 0.62, 7),
    ("staked-ether", "steth", "Lido Staked Ether", 3595, 8),
    ("dogecoin", "doge", "Dogecoin", 0.15, 9),
    ("cardano", "ada", "Cardano", 0.48, 10),
    ("tron", "trx", "TRON", 0.135, 11),
    ("avalanche-2", "avax", "Avalanche", 32, 12),
    ("shiba-inu", "shib", "Shiba Inu", 0.000021, 13),
    ("polkadot", "dot", "Polkadot", 6.1, 14),
    ("chainlink", "link", "Chainlink", 14.2, 15),
    ("bitcoin-cash", "bch", "Bitcoin Cash", 420, 16),
    ("near", "near", "NEAR Protocol", 5.4, 17),
    ("litecoin", "ltc", "Litecoin", 78, 18),
    ("polygon", "matic", "Polygon", 0.65, 19),
    ("internet-computer", "icp", "Internet Computer", 10.8, 20),
]

data = []
for coin_id, symbol, name, base_price, rank in COINS:
    price_change_24h = round(np.random.normal(0, 4.5), 2)
    price = round(base_price * (1 + np.random.normal(0, 0.01)), 6)
    # realistic power-law-ish market cap decay by rank (top coins dominate, but not 100%)
    decay = 1.32e12 * (rank ** -1.35)
    market_cap = int(decay * np.random.uniform(0.9, 1.1))
    ath = round(price * np.random.uniform(1.3, 4.5), 6)
    pct_below_ath = round(-100 * (1 - price / ath), 2)

    data.append({
        "id": coin_id,
        "symbol": symbol,
        "name": name,
        "image": f"https://example.com/{coin_id}.png",
        "current_price": price,
        "market_cap": market_cap,
        "market_cap_rank": rank,
        "fully_diluted_valuation": int(market_cap * np.random.uniform(1.0, 1.4)),
        "total_volume": int(market_cap * np.random.uniform(0.02, 0.12)),
        "high_24h": round(price * 1.03, 6),
        "low_24h": round(price * 0.97, 6),
        "price_change_24h": round(price * price_change_24h / 100, 6),
        "price_change_percentage_24h": price_change_24h,
        "market_cap_change_24h": int(market_cap * price_change_24h / 100),
        "market_cap_change_percentage_24h": price_change_24h,
        "circulating_supply": int(market_cap / price) if price > 0 else 0,
        "total_supply": int(market_cap / price * 1.1) if price > 0 else 0,
        "max_supply": None,
        "ath": ath,
        "ath_change_percentage": pct_below_ath,
        "ath_date": "2021-11-10T00:00:00.000Z",
        "atl": round(price * 0.02, 8),
        "atl_change_percentage": round(np.random.uniform(500, 50000), 1),
        "atl_date": "2015-01-01T00:00:00.000Z",
        "last_updated": "2026-07-08T12:00:00.000Z",
    })

os.makedirs("data/raw", exist_ok=True)
path = "data/raw/market_data_20260708T120000Z.json"
with open(path, "w") as f:
    json.dump(data, f, indent=2)

print(f"Mock fixture saved: {path} ({len(data)} coins)")
