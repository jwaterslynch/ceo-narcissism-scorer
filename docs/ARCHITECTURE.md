# Architecture notes

## Current scope (prototype)

- **Input**: plain text or HTML (local files; URLs supported for ad-hoc testing).
- **Core**: dictionary-based matching against a narcissism lexicon (single and multi-word phrases).
- **Negation**: simple backwards scope check (configurable token window).
- **Output**: per-dimension counts, per-dimension rates (per 1,000 tokens), overall index.

## Planned extension points

### Earnings calls
- Speaker segmentation (CEO only; prepared vs Q&A)
- Unit of analysis options: CEO-call, CEO-quarter, CEO-year
- Batch processing + caching

### Company reports
- PDF-to-text extraction (if needed)
- Section-based scoring (chair letter vs strategic report vs risk factors)

### Validation
- Convergent validity: correlate with known proxies (e.g., photo prominence, compensation ratios)
- Discriminant validity: show weak correlation with generic positivity/sentiment
- Predictive validity: test association with market reactions or strategic outcomes
- Reliability: stability across nearby periods for the same CEO (where theoretically expected)

### Deployment
- Streamlit is the quickest path for a web UI.
- A later step could be: FastAPI backend + lightweight frontend.
