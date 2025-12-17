# Quick start: fetching + scoring public reports

## 1) Fetch latest SEC filing (10-K / 10-Q)
python scripts/fetch_sec_reports.py AAPL 10-K --email you@domain.com

## 2) Score the fetched filing
python scripts/fetch_and_score.py report AAPL --form 10-K --email you@domain.com --neg-scope 6

Outputs JSON into:
outputs/sec_scored/
