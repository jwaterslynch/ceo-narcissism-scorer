import argparse
import os
import sys
from pathlib import Path
from typing import Optional

import requests


FINNHUB_BASE = "https://finnhub.io/api/v1"


def http_get(url: str, params: dict, timeout: int = 60) -> requests.Response:
    r = requests.get(url, params=params, timeout=timeout)
    r.raise_for_status()
    return r


def fetch_latest_transcript(ticker: str, api_key: str) -> dict:
    url = f"{FINNHUB_BASE}/stock/transcripts"
    params = {"symbol": ticker.upper(), "token": api_key}
    return http_get(url, params=params).json()


def save_transcript_payload(payload: dict, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(str(payload), encoding="utf-8")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("ticker", help="Ticker, e.g., AAPL")
    p.add_argument("--out", default="data/raw/finnhub", help="Output directory")
    p.add_argument("--api-key", default=None, help="Finnhub API key (or set FINNHUB_API_KEY env var)")
    args = p.parse_args()

    api_key = args.api_key or os.environ.get("FINNHUB_API_KEY")
    if not api_key:
        print("ERROR: Finnhub API key missing. Set FINNHUB_API_KEY or pass --api-key", file=sys.stderr)
        return 1

    try:
        payload = fetch_latest_transcript(args.ticker, api_key)
        out_dir = Path(args.out) / args.ticker.upper()
        out_path = out_dir / "transcript_payload.txt"
        save_transcript_payload(payload, out_path)
        print(f"Saved payload: {out_path}")
        print("Inspect payload structure to locate transcript text fields for your entitlement level.")
        return 0
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
