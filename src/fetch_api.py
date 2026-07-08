"""
Fetches cryptocurrency market data from the CoinGecko public API (no key required).
Handles pagination, rate limiting (CoinGecko's free tier allows ~10-30 calls/min),
retries with exponential backoff, and saves raw responses for auditability.

API docs: https://www.coingecko.com/en/api/documentation
Endpoint used: GET /api/v3/coins/markets
"""
import requests
import time
import json
import os
from datetime import datetime, timezone

BASE_URL = "https://api.coingecko.com/api/v3/coins/markets"
RAW_DIR = "data/raw"
MAX_RETRIES = 4
BASE_BACKOFF_SECONDS = 2


def fetch_page(page: int, per_page: int = 100, vs_currency: str = "usd") -> list:
    """
    Fetch a single page of market data. Retries on 429 (rate limit) and 5xx
    errors with exponential backoff. Raises on repeated failure so the
    pipeline fails loudly rather than silently returning partial data.
    """
    params = {
        "vs_currency": vs_currency,
        "order": "market_cap_desc",
        "per_page": per_page,
        "page": page,
        "price_change_percentage": "24h",
    }

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = requests.get(BASE_URL, params=params, timeout=15)
        except requests.exceptions.RequestException as e:
            if attempt == MAX_RETRIES:
                raise RuntimeError(f"Network error fetching page {page} after {MAX_RETRIES} attempts: {e}")
            time.sleep(BASE_BACKOFF_SECONDS * attempt)
            continue

        if resp.status_code == 200:
            return resp.json()

        if resp.status_code == 429:
            # rate limited — back off longer, respect Retry-After if present
            wait = int(resp.headers.get("Retry-After", BASE_BACKOFF_SECONDS * attempt * 2))
            print(f"Rate limited on page {page}, waiting {wait}s (attempt {attempt}/{MAX_RETRIES})")
            time.sleep(wait)
            continue

        if 500 <= resp.status_code < 600:
            time.sleep(BASE_BACKOFF_SECONDS * attempt)
            continue

        # 4xx other than 429 — not retryable
        resp.raise_for_status()

    raise RuntimeError(f"Failed to fetch page {page} after {MAX_RETRIES} attempts")


def fetch_market_data(n_pages: int = 3, per_page: int = 100) -> list:
    """Fetch multiple pages, pausing between calls to respect rate limits."""
    all_coins = []
    for page in range(1, n_pages + 1):
        print(f"Fetching page {page}/{n_pages}...")
        data = fetch_page(page, per_page=per_page)
        all_coins.extend(data)
        if page < n_pages:
            time.sleep(1.5)  # be a polite API citizen even under the rate limit
    return all_coins


def save_raw(data: list, raw_dir: str = RAW_DIR) -> str:
    os.makedirs(raw_dir, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    path = os.path.join(raw_dir, f"market_data_{ts}.json")
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
    return path


if __name__ == "__main__":
    coins = fetch_market_data(n_pages=3)
    path = save_raw(coins)
    print(f"Saved {len(coins)} coins to {path}")
