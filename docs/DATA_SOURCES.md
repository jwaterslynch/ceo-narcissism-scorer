# Data sources for prototyping

This project supports two prototype data streams:

1) Company reports (10-K / 10-Q) via SEC EDGAR (free)
2) Earnings call transcripts via vendor API (Finnhub) or manual text capture

## SEC EDGAR (company reports)
- No API key required
- Requires a descriptive User-Agent with contact email
- Fetches filing HTML and extracts text for scoring

Command:
python scripts/fetch_sec_reports.py AAPL 10-K --email you@domain.com

Output:
data/raw/sec/<TICKER>/<FORM>/<ACCESSION>/filing.html
data/raw/sec/<TICKER>/<FORM>/<ACCESSION>/filing.txt

## Finnhub (earnings call transcripts)
- Requires FINNHUB_API_KEY
- Transcript text availability depends on entitlement level
- This script saves the raw payload for inspection

Command:
export FINNHUB_API_KEY="..."
python scripts/fetch_finnhub_transcripts.py AAPL

## Refinitiv / Workspace
- Standard desktop APIs can connect to market data
- Full transcript text is often not available through standard APIs unless you have specific entitlements (e.g., StreetEvents/Knowledge Direct)
