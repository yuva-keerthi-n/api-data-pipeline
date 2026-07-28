# API Data Pipeline — Crypto Market Data

## Business Problem
Analysts often need to pull data from external APIs on a schedule rather than working from static exports — market data, product catalogs, weather, whatever the business depends on. Doing that reliably means handling the unglamorous parts: rate limits, transient failures, and API responses that don't always come back clean. A pipeline that breaks on the first hiccup isn't usable in production.

This project builds a small but production-shaped pipeline against a real public API (CoinGecko), demonstrating the parts that actually matter: retry logic, rate-limit handling, data validation, and a clean fetch → transform → analyze structure.

## Approach
- **Fetch** (`src/fetch_api.py`): calls CoinGecko's `/coins/markets` endpoint, with:
  - Exponential backoff retries on network errors and 5xx responses
  - Explicit handling of HTTP 429 (rate limited), respecting the `Retry-After` header when present
  - Raw responses saved to `data/raw/` with a timestamp, so every pull is auditable
- **Transform** (`src/transform.py`): flattens and cleans the raw JSON — renames fields to clear names, validates the response has the fields the pipeline depends on (fails loudly instead of silently passing bad data downstream), drops duplicate/incomplete rows
- **Analyze** (`src/analysis.py`): top gainers/losers, market cap concentration, distance from all-time high

## A note on testing in this environment
This build environment has no internet access, so the live fetch step couldn't be executed here. To still prove the pipeline logic actually works, `src/make_mock_fixture.py` generates a realistic mock API response matching CoinGecko's real schema exactly, and the transform/analysis steps were run and verified against it (see Key Findings below — those numbers come from that verified run).

The retry/rate-limit logic in `fetch_api.py` is tested with mocked HTTP responses in `tests/test_pipeline.py` (simulating a 429, a 500, and a clean 200), so that logic is verified without needing a live connection.

**To run it against the real live API**, just run `python3 run_pipeline.py` with internet access — no code changes needed, `fetch_api.py` calls the real endpoint directly.

## Key Findings (from verified mock run)
| Metric | Result |
|---|---|
| Top gainer (24h) | Bitcoin, +8.05% |
| Top loser (24h) | Chainlink, -13.12% |
| Market concentration | Top 10 coins hold 89% of total market cap in sample |
| Furthest below all-time high | TRON, -77% from ATH |

## Tech Stack
Python · Requests · Pandas · pytest-style unit tests (unittest.mock)

## Project Structure
```
├── src/
│   ├── fetch_api.py          # Live API calls, retry/backoff, rate-limit handling
│   ├── transform.py          # Clean + validate raw JSON -> DataFrame
│   ├── analysis.py           # Top movers, market concentration
│   └── make_mock_fixture.py  # Generates offline test fixture (schema-accurate)
├── data/
│   ├── raw/                  # Raw API responses (JSON, timestamped)
│   └── processed/            # Cleaned CSV output
├── tests/
│   └── test_pipeline.py      # Mocked-HTTP tests for retry logic + transform/analysis tests
├── run_pipeline.py           # Orchestrates fetch -> transform -> analyze
```

## How to Run
**Live (requires internet):**
```bash
pip install -r requirements.txt
python3 run_pipeline.py
```

**Offline demo (what was verified in this build):**
```bash
pip install -r requirements.txt
python3 src/make_mock_fixture.py
python3 src/transform.py
python3 src/analysis.py
```

**Tests:**
```bash
python3 tests/test_pipeline.py
```

## Author
**Yuva Keerthi**
