# Quick Start: Fetching Data for Narcissism Scoring

## Overview

Since earnings call transcripts are not available via the standard Eikon Data API, we've set up alternative data sources for prototyping:

1. **SEC EDGAR API** - Company reports (10-K, 10-Q, shareholder letters)
2. **Finnhub API** - Earnings call transcripts (requires free API key)

## Setup

### 1. SEC EDGAR (No API Key Needed)

SEC EDGAR is free and requires no API key, but you should set a User-Agent header.

Edit `scripts/fetch_sec_edgar.py` and update the User-Agent:
```python
SEC_HEADERS = {
    "User-Agent": "Your Name your.email@example.com",  # Update this
    ...
}
```

### 2. Finnhub (Free API Key Required)

1. Sign up at https://finnhub.io (free tier: 60 API calls/minute)
2. Get your API key from the dashboard
3. Add to `.env` file:
   ```
   FINNHUB_API_KEY=your_api_key_here
   ```
   Or set as environment variable:
   ```bash
   export FINNHUB_API_KEY="your_api_key_here"
   ```

## Usage

### Fetch Company Reports (10-K)

```bash
cd ceo_narcissism_tool
source .venv/bin/activate
python scripts/fetch_sec_edgar.py
```

This will:
- Fetch latest 10-K for AAPL, MSFT, GOOGL
- Save to `data/raw/sec_reports/`
- Display summary

### Fetch Earnings Call Transcripts

```bash
# Make sure FINNHUB_API_KEY is set
python scripts/fetch_finnhub_transcripts.py
```

This will:
- Fetch most recent earnings call transcripts for AAPL, MSFT, GOOGL
- Save to `data/raw/finnhub_transcripts/`
- Display summary

### Score the Fetched Data

Once you have transcripts/reports:

```bash
# Score transcripts
python -m narc_score batch \
  --input data/raw/finnhub_transcripts \
  --output outputs/transcript_scores.csv \
  --scale-0-10

# Score company reports
python -m narc_score batch \
  --input data/raw/sec_reports \
  --output outputs/report_scores.csv \
  --scale-0-10
```

## Workflow Example

```bash
# 1. Fetch data
python scripts/fetch_finnhub_transcripts.py

# 2. Score transcripts
python -m narc_score batch \
  --input data/raw/finnhub_transcripts \
  --output outputs/transcript_scores.csv \
  --scale-0-10

# 3. View results
cat outputs/transcript_scores.csv
```

## Next Steps

1. **Test with sample data** - Fetch a few transcripts/reports and score them
2. **Extract CEO segments** - Parse transcripts to isolate CEO speech (prepared remarks vs Q&A)
3. **Build dataset** - Aggregate scores by CEO-quarter or CEO-year
4. **Check Refinitiv entitlements** - Contact account rep about StreetEvents V2 / Knowledge Direct API access

## Alternative: Financial Modeling Prep (FMP)

If Finnhub doesn't work, you can also use FMP:

1. Sign up at https://financialmodelingprep.com
2. Get API key
3. Similar script structure (see `scripts/fetch_fmp_transcripts.py` - to be created)

