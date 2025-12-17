# Roadmap (suggested)

1. **Get the pipeline stable**
   - finalise tokenisation rules
   - confirm phrase matching behaviour (overlaps, multi-word phrases)
   - tune negation scope rules on a small hand-checked set

2. **Earnings call ingestion**
   - export transcripts from Refinitiv/Eikon
   - parse and isolate CEO turns
   - store CEO text in `data/processed/` with stable ids

3. **Initial validation**
   - sanity checks on known high/low promotional texts
   - replicate a published association (e.g., narcissism proxy vs some strategic choice) if feasible

4. **Scaling and research use**
   - score the full corpus
   - build regression-ready datasets (panel structure, controls, fixed effects)

5. **If needed: supervised model**
   - define labels (human coding, proxy measures, or weak supervision)
   - train/evaluate an open-language model
