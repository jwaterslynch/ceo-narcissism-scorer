# Earnings Call Transcripts via Eikon/Refinitiv - Findings

## Summary

✅ **We can find earnings call transcript headlines** via the news API  
⚠️ **Full transcript content is NOT available** via the standard Eikon Data API  
✅ **Transcripts ARE available** in Eikon Desktop UI via Advanced Events Search

## What We Tested

### 1. Standard Data Fields (TR.*)
**Result:** ❌ No earnings call transcript fields available
- Tested: `TR.EarningsCallDate`, `TR.EarningsCallTranscript`, `TR.Events`, etc.
- All returned "Unable to resolve field" errors
- Standard TR fields focus on financial data, not transcripts

### 2. News API
**Result:** ⚠️ Partial success
- ✅ Can find headlines mentioning "earnings call transcript"
- ✅ Can retrieve news stories
- ❌ Full transcript content not in news stories (stories are often links/summaries)

**Example search:**
```python
import lseg.data as ld
ld.open_session('desktop.workspace')

# Find transcript headlines
headlines = ld.news.get_headlines(
    query="R:AAPL.O AND transcript",
    count=20
)

# Found headlines like:
# - "Apple Inc. (AAPL) Q4 2025 Earnings Call Transcript"
# - "Q3 2025 Apple Inc Earnings Call Transcript"
```

### 3. Corporate Events
**Result:** ❌ No direct event/transcript API access
- No standard fields for corporate events with transcript content
- Events data focuses on dates/types, not content

## How to Access Transcripts

### Option 1: Eikon Desktop UI (Recommended for Manual Collection)

1. **Open Eikon Desktop** (Refinitiv Workspace)
2. **Type `ADVEV`** in the search bar (Advanced Events Search)
3. **Set filters:**
   - Event Type: `Earnings & Corporate` → `Earnings Conference Call`
   - Content Type: `Transcripts`
   - Date range, company, etc.
4. **Export transcripts:**
   - Click on transcript links (marked with 'T' icon)
   - Copy/paste or export to text files
   - Save in `data/raw/transcripts/` for processing

**Pros:**
- Full transcript content available
- Can filter by company, date, event type
- Reliable access if you have Eikon license

**Cons:**
- Manual process (not automated)
- Time-consuming for large datasets
- Requires UI interaction

### Option 2: StreetEvents / Knowledge Direct (If Licensed)

If you have access to StreetEvents or Knowledge Direct products:
- These may provide API access to transcripts
- Contact Refinitiv support to check your entitlements
- May require additional licensing

### Option 3: RavenPack (If Available)

If you have RavenPack access:
- Check if it includes earnings call transcript content
- May have API access to transcripts
- Verify with your RavenPack account

### Option 4: Third-Party Sources (For Research)

For research prototypes, consider:
- Seeking Alpha (has transcript pages, but may require scraping)
- Company investor relations websites
- SEC filings (some include transcripts)

## Recommended Workflow

### For Prototype/Research Phase:

1. **Manual Collection:**
   - Use Eikon UI to find and export 10-20 sample transcripts
   - Save as text files in `data/raw/transcripts/`
   - Process with existing narcissism scoring pipeline

2. **Automate Processing:**
   - Use `narc_score` CLI to batch score transcripts
   - Extract CEO segments (prepared remarks vs Q&A)
   - Build initial dataset for validation

3. **Scale Up:**
   - Once validated, decide on production data source
   - Consider licensing StreetEvents/Knowledge Direct if needed
   - Or continue with manual export for research scope

### Scripts Created

1. **`scripts/search_earnings_calls.py`**
   - Searches news API for earnings call transcript headlines
   - Useful for finding when transcripts are available
   - Can identify companies with recent earnings calls

2. **`scripts/get_transcript_content.py`**
   - Attempts to retrieve full transcript content from news stories
   - Currently finds headlines but not full content
   - Useful for testing if API access becomes available

3. **`scripts/test_earnings_calls.py`**
   - Comprehensive test of various approaches
   - Tests fields, news, events APIs

## Next Steps

1. ✅ **Test connection** - Done (LSEG Data Library working)
2. ✅ **Search for transcripts** - Done (found headlines via news API)
3. ⏭️ **Manual export** - Export sample transcripts from Eikon UI
4. ⏭️ **Process transcripts** - Use existing scoring pipeline
5. ⏭️ **Check entitlements** - Contact Refinitiv about StreetEvents/Knowledge Direct API access

## Code Examples

### Finding Transcript Headlines

```python
import lseg.data as ld
from datetime import datetime, timedelta

ld.open_session('desktop.workspace')

# Search for earnings call transcripts
headlines = ld.news.get_headlines(
    query="R:AAPL.O AND transcript",
    count=20,
    start=(datetime.now() - timedelta(days=180)).strftime('%Y-%m-%dT%H:%M:%S'),
)

# Filter for earnings calls
earnings = headlines[
    headlines['headline'].str.contains('earnings call|Q1|Q2|Q3|Q4', case=False)
]

print(earnings[['headline', 'date']])
```

### Processing Exported Transcripts

```bash
# Once you have transcripts as text files:
python -m narc_score batch \
  --input data/raw/transcripts \
  --output outputs/transcript_scores.csv \
  --scale-0-10
```

## References

- [Eikon Advanced Events Search Guide](https://library.answers.nyu.edu/faq/395172)
- [Refinitiv Community Discussion on Transcripts](https://community.developers.refinitiv.com/discussion/18990)
- LSEG Data Library Documentation

