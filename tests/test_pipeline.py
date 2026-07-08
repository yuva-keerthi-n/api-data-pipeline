"""
Tests the fetch retry/backoff logic (with a mocked HTTP layer, since this
sandbox has no internet) and the transform/analysis logic against the
mock fixture. No real network calls are made in these tests.
"""
import sys, os, json
from unittest.mock import patch, MagicMock
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import fetch_api
import transform
import analysis


def test_fetch_page_success():
    mock_resp = MagicMock(status_code=200)
    mock_resp.json.return_value = [{"id": "bitcoin"}]
    with patch("requests.get", return_value=mock_resp) as mock_get:
        result = fetch_api.fetch_page(1)
        assert result == [{"id": "bitcoin"}]
        mock_get.assert_called_once()


def test_fetch_page_retries_on_rate_limit_then_succeeds():
    rate_limited = MagicMock(status_code=429, headers={"Retry-After": "0"})
    success = MagicMock(status_code=200)
    success.json.return_value = [{"id": "ethereum"}]
    with patch("requests.get", side_effect=[rate_limited, success]):
        with patch("time.sleep"):  # don't actually wait during tests
            result = fetch_api.fetch_page(1)
            assert result == [{"id": "ethereum"}]


def test_fetch_page_raises_after_max_retries():
    always_fails = MagicMock(status_code=500)
    with patch("requests.get", return_value=always_fails):
        with patch("time.sleep"):
            try:
                fetch_api.fetch_page(1)
                assert False, "should have raised"
            except RuntimeError:
                pass


def test_transform_produces_expected_columns():
    raw_path = os.path.join(os.path.dirname(__file__), "..", "data", "raw", "market_data_20260708T120000Z.json")
    with open(raw_path) as f:
        raw = json.load(f)
    df = transform.transform(raw)
    expected = {"coin_id","symbol","name","price_usd","market_cap_usd","market_cap_rank",
                "volume_24h_usd","price_change_pct_24h","circulating_supply",
                "all_time_high_usd","pct_below_ath"}
    assert expected.issubset(set(df.columns))
    assert len(df) > 0
    assert df["price_usd"].notna().all()


def test_transform_raises_on_missing_fields():
    bad_raw = [{"id": "bitcoin", "symbol": "btc"}]  # missing most required fields
    try:
        transform.transform(bad_raw)
        assert False, "should have raised ValueError"
    except ValueError:
        pass


def test_market_concentration_bounded():
    df = analysis.load(os.path.join(os.path.dirname(__file__), "..", "data", "processed", "market_data.csv"))
    conc = analysis.market_concentration(df, top_n=10)
    assert 0 < conc <= 100


def test_top_gainers_sorted_descending():
    df = analysis.load(os.path.join(os.path.dirname(__file__), "..", "data", "processed", "market_data.csv"))
    gainers = analysis.top_gainers(df, n=5)
    values = gainers["price_change_pct_24h"].tolist()
    assert values == sorted(values, reverse=True)


if __name__ == "__main__":
    tests = [v for k, v in list(globals().items()) if k.startswith("test_")]
    passed = 0
    for t in tests:
        try:
            t()
            print(f"PASS: {t.__name__}")
            passed += 1
        except AssertionError as e:
            print(f"FAIL: {t.__name__} — {e}")
        except Exception as e:
            print(f"ERROR: {t.__name__} — {type(e).__name__}: {e}")
    print(f"\n{passed}/{len(tests)} tests passed")
