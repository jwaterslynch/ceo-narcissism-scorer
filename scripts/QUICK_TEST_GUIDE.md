# Quick Test Guide: Comparing Companies

## Test Companies (Expected Score Ranges)

### Lower "Narcissistic Rhetoric" Style
- NEE (NextEra Energy) - utility/regulated
- SO (Southern Company) - utility  
- DUK (Duke Energy) - utility
- PG (Procter & Gamble) - steady, disciplined
- JNJ (Johnson & Johnson) - conservative, risk-aware

### Medium (Baseline)
- AAPL (Apple) - baseline
- MSFT (Microsoft)
- GOOGL (Alphabet)
- COST (Costco)

### Higher "Self-Promotional / Visionary" Tone
- TSLA (Tesla) - visionary, leadership-focused
- NVDA (NVIDIA) - disruption narrative
- META (Meta) - mission-driven
- PLTR (Palantir) - leadership emphasis
- NFLX (Netflix)

## Running the Tests

### Option 1: One by One

```bash
cd ceo_narcissism_tool
source .venv/bin/activate

# Replace YOUR_EMAIL@DOMAIN.COM with your actual email
python scripts/fetch_and_score.py report AAPL --form 10-K --email YOUR_EMAIL@DOMAIN.COM
python scripts/fetch_and_score.py report MSFT --form 10-K --email YOUR_EMAIL@DOMAIN.COM
python scripts/fetch_and_score.py report TSLA --form 10-K --email YOUR_EMAIL@DOMAIN.COM
python scripts/fetch_and_score.py report DUK --form 10-K --email YOUR_EMAIL@DOMAIN.COM
python scripts/fetch_and_score.py report JNJ --form 10-K --email YOUR_EMAIL@DOMAIN.COM
python scripts/fetch_and_score.py report PLTR --form 10-K --email YOUR_EMAIL@DOMAIN.COM
python scripts/fetch_and_score.py report NVDA --form 10-K --email YOUR_EMAIL@DOMAIN.COM
python scripts/fetch_and_score.py report META --form 10-K --email YOUR_EMAIL@DOMAIN.COM
```

### Option 2: Batch Script

```bash
python scripts/batch_score_companies.py \
  --tickers AAPL MSFT TSLA DUK JNJ PLTR NVDA META \
  --form 10-K \
  --email YOUR_EMAIL@DOMAIN.COM
```

## Comparing Results

After scoring multiple companies, compare them:

```bash
python scripts/compare_scores.py outputs/sec_scored
```

This will show:
- Overall scores ranked
- Per-dimension breakdown
- Dimension variability analysis

## What to Look For

1. **Overall scores** - Should show pattern: utilities < tech baseline < visionary tech
2. **Dimension drivers** - Which dimensions (Exhibitionism, Vanity, etc.) drive differences
3. **Expected pattern**: DUK < AAPL < TSLA (roughly)

## Important Notes

1. **Same form type** - Compare 10-K with 10-K (don't mix 10-Q initially)
2. **Pronoun issue** - The "we/our" pronoun issue affects earnings calls more than SEC filings
3. **Interpretation** - This measures "rhetorical style" not "CEO personality"
4. **SEC server** - If you get 503 errors, wait a few minutes and retry (SEC rate limiting)

## Output Location

Scores are saved to: `outputs/sec_scored/`

Each file: `{TICKER}_{FORM}_{ACCESSION}.json`

