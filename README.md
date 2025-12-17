# CEO Narcissism & Narcissistic Rhetoric Scoring (prototype)

This repo is a starter kit for scoring text using a narcissism lexicon (dictionary) plus basic negation handling.

It is designed to support two related use-cases:
- **CEO earnings calls**: score CEO language (e.g., Q&A segments) to produce a *CEO narcissism* proxy.
- **Company reports**: score corporate narratives to produce a *narcissistic rhetoric* proxy.

The current implementation is **dictionary-based** (closed-language). It is a pragmatic first step:
- easy to run,
- easy to audit,
- easy to iterate in Cursor.

It is **not** a clinical diagnostic tool.

## What you get

- A Python package (`src/narc_score/`) that:
  - loads a lexicon from `data/lexicon/Narcissim.xlsx`,
  - tokenises input text,
  - matches single- and multi-word phrases (greedy, non-overlapping),
  - applies basic negation scope handling (configurable),
  - produces per-dimension counts and normalised rates.
- A CLI:
  - score a single file: `python -m narc_score score --input path/to/file.txt`
  - score a directory: `python -m narc_score batch --input path/to/folder --output out.csv`
- A Streamlit demo app (`app/streamlit_app.py`) for quick manual testing.

## Quick start

Create a virtual environment, then install deps:

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

Run the demo scoring on the included sample texts:

```bash
python -m narc_score batch --input data/sample_texts --output outputs/sample_scores.csv --scale-0-10
```

Run the Streamlit app:

```bash
streamlit run app/streamlit_app.py
```

## Outputs and scoring

For each document we compute:
- total tokens
- per-dimension match counts
- per-dimension rates (matches per 1,000 tokens)
- an overall index (sum of per-dimension rates)
- optional 0–10 scaling (min–max within a batch)

The index is intentionally simple. Once you have a corpus of earnings calls / reports, you can:
- tune negation scope rules,
- refine tokenisation,
- add speaker segmentation,
- calibrate scores (e.g., z-scores by industry-year),
- move to supervised models if you later create reliable labels.

## Where to put your real data

Suggested:
- `data/raw/` for raw transcripts or reports (do not commit if licensed)
- `data/processed/` for cleaned CEO-only text (one file per CEO-year or CEO-call)

## Data Sources

Earnings call transcripts are **not available** via the standard Eikon Data API. For prototyping, we've set up:

- **SEC EDGAR API** - Company reports (10-K, 10-Q) - Free, no API key needed
- **Finnhub API** - Earnings call transcripts - Free tier available

See `docs/QUICK_START_DATA.md` for setup and usage.

For production, check your Refinitiv entitlements for StreetEvents V2 / Knowledge Direct API access.

## Licence

MIT for the code in this repository. The lexicon file in `data/lexicon/` was supplied to you by your collaborator; treat it as project data, not a general-purpose open resource.
