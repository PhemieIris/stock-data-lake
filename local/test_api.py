"""
Alpha Vantage API smoke test (TIME_SERIES_DAILY).

Usage:
    pip install requests
    cp ../.env.example ../.env and set ALPHAVANTAGE_API_KEY
    python test_api.py
    python test_api.py --ticker MSFT
    python test_api.py --full
    python test_api.py --selftest

Each live run costs one request of the free-tier daily quota (about 25 per day).
--selftest runs offline and uses no quota.
"""
import argparse
import os
import sys

import requests

BASE_URL = "https://www.alphavantage.co/query"
TIMEOUT_SECONDS = 15


class AlphaVantageError(Exception):
    pass


def load_api_key():
    key = os.getenv("ALPHAVANTAGE_API_KEY")
    if key:
        return key
    env_path = os.path.join(os.path.dirname(__file__), "..", ".env")
    if os.path.exists(env_path):
        with open(env_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith("ALPHAVANTAGE_API_KEY="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def check_payload(payload):
    if "Error Message" in payload:
        raise AlphaVantageError(f"Error Message: {payload['Error Message']}")
    if "Note" in payload:
        raise AlphaVantageError(f"Note (usually quota exceeded): {payload['Note']}")
    if "Information" in payload:
        raise AlphaVantageError(f"Information (quota, premium endpoint or key): {payload['Information']}")
    if "Time Series (Daily)" not in payload:
        raise AlphaVantageError(f"Unexpected response, keys: {list(payload)}")


def parse_daily(payload):
    check_payload(payload)
    rows = []
    for trade_date, v in payload["Time Series (Daily)"].items():
        rows.append(
            {
                "trade_date": trade_date,
                "open": float(v["1. open"]),
                "high": float(v["2. high"]),
                "low": float(v["3. low"]),
                "close": float(v["4. close"]),
                "volume": int(v["5. volume"]),
            }
        )
    rows.sort(key=lambda r: r["trade_date"])
    return rows


def fetch_daily(ticker, api_key, outputsize="compact"):
    params = {
        "function": "TIME_SERIES_DAILY",
        "symbol": ticker,
        "outputsize": outputsize,
        "apikey": api_key,
    }
    resp = requests.get(BASE_URL, params=params, timeout=TIMEOUT_SECONDS)
    resp.raise_for_status()
    return resp.json()


def test_api(ticker, outputsize):
    api_key = load_api_key()
    if not api_key:
        print("FAIL: ALPHAVANTAGE_API_KEY is not set (environment variable or .env).")
        return False

    print(f"Calling Alpha Vantage: ticker={ticker}, outputsize={outputsize}")
    try:
        payload = fetch_daily(ticker, api_key, outputsize)
        rows = parse_daily(payload)
    except requests.exceptions.Timeout:
        print(f"FAIL: timeout after {TIMEOUT_SECONDS}s.")
        return False
    except requests.exceptions.RequestException as e:
        print(f"FAIL: network or HTTP error: {e}")
        return False
    except AlphaVantageError as e:
        print(f"FAIL: {e}")
        return False
    except ValueError as e:
        print(f"FAIL: invalid data: {e}")
        return False

    print(f"OK: {len(rows)} days, {rows[0]['trade_date']} to {rows[-1]['trade_date']}")
    print(f"Latest row: {rows[-1]}")
    if len(rows) < 50:
        print("WARNING: fewer than 50 days, not enough for SMA50.")
    return True


def selftest():
    ok = True

    def expect_error(name, payload, keyword):
        nonlocal ok
        try:
            parse_daily(payload)
            print(f"FAIL {name}: expected an error")
            ok = False
        except AlphaVantageError as e:
            if keyword in str(e):
                print(f"PASS {name}")
            else:
                print(f"FAIL {name}: unexpected message: {e}")
                ok = False

    expect_error("quota note", {"Note": "Thank you for using Alpha Vantage"}, "Note")
    expect_error("information message", {"Information": "premium endpoint"}, "Information")
    expect_error("invalid ticker", {"Error Message": "Invalid API call"}, "Error Message")
    expect_error("unexpected payload", {"foo": "bar"}, "Unexpected response")

    good = {
        "Meta Data": {"2. Symbol": "AAPL"},
        "Time Series (Daily)": {
            "2026-12-08": {"1. open": "10", "2. high": "12", "3. low": "9", "4. close": "11", "5. volume": "1000"},
            "2026-12-07": {"1. open": "9", "2. high": "11", "3. low": "8", "4. close": "10", "5. volume": "900"},
        },
    }
    rows = parse_daily(good)
    if len(rows) == 2 and rows[0]["trade_date"] == "2026-12-07" and rows[1]["close"] == 11.0 and rows[1]["volume"] == 1000:
        print("PASS valid payload parsing and ascending date order")
    else:
        print(f"FAIL valid payload parsing: {rows}")
        ok = False

    print("SELFTEST:", "PASS" if ok else "FAIL")
    return ok


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Alpha Vantage API smoke test")
    parser.add_argument("--ticker", default="AAPL")
    parser.add_argument("--full", action="store_true")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()

    if args.selftest:
        sys.exit(0 if selftest() else 1)
    sys.exit(0 if test_api(args.ticker.upper(), "full" if args.full else "compact") else 1)
