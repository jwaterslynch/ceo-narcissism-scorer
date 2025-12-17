# SEC API Access Issue

## Current Status

**Issue:** The SEC `data.sec.gov/submissions/` endpoint is returning **403 Forbidden** with `MissingAuthenticationTokenException`.

**Test Results:**
```bash
$ curl -I -H "User-Agent: AcademicResearch/1.0 research@example.edu" \
  https://data.sec.gov/submissions/CIK0000320193.json

HTTP/2 403
x-amzn-errortype: MissingAuthenticationTokenException
```

**What Works:**
- ✅ `www.sec.gov/files/company_tickers.json` - Returns 200 OK
- ✅ Direct filing URLs (if you have accession number)

**What Doesn't Work:**
- ❌ `data.sec.gov/submissions/CIK{cik}.json` - Returns 403 Forbidden

## Possible Causes

1. **API Access Changes:** SEC may have restricted `data.sec.gov` endpoints
2. **Authentication Required:** May now require API keys or tokens
3. **Geographic/Rate Limiting:** May be blocking automated requests
4. **Temporary Issue:** Could be temporary maintenance/restriction

## Workarounds

### Option 1: Use EDGAR Search Interface
The HTML search interface at `www.sec.gov/cgi-bin/browse-edgar` still works and can be scraped (with proper delays and User-Agent).

### Option 2: Manual Download
For prototyping, manually download filings from SEC website and place in `data/raw/sec/` directory.

### Option 3: Alternative Data Sources
- Use Finnhub for earnings call transcripts
- Use other financial data providers for company reports

### Option 4: Check SEC Developer Resources
- Check if SEC has new API registration requirements
- Look for official SEC developer documentation updates

## Next Steps

1. Monitor SEC API status
2. Check SEC developer documentation for changes
3. Consider using EDGAR HTML interface with proper scraping (respectful delays)
4. For now, use manual downloads or alternative sources for prototyping

## References

- SEC EDGAR: https://www.sec.gov/edgar/searchedgar/companysearch.html
- SEC Developer Resources: https://www.sec.gov/developer

