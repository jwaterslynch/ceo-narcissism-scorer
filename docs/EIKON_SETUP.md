# Refinitiv Eikon/Workspace Data API Setup Guide

## Current Status

✅ **Workspace/Eikon Desktop is running** - Port 9001 is open and responding  
✅ **Python libraries installed** - Both `eikon` and `lseg-data` packages are installed  
✅ **API key configured** - Set via environment variable  
✅ **Connection working** - Successfully tested with LSEG Data Library

## How It Works

**Important:** Your Python code doesn't talk to the Workspace/Eikon GUI directly. It connects to a local "Data API Proxy" service that Workspace/Eikon runs on your machine (typically on `localhost:9000` or `localhost:9001`).

- Workspace/Eikon Desktop must be **running and logged in**
- The proxy service runs automatically when Workspace/Eikon is running
- Python libraries connect to this local proxy, not the desktop application itself

## Test Scripts

We've created test scripts for both libraries:

### 1. `scripts/test_lseg_connection.py` ✅ **RECOMMENDED**
Uses the newer LSEG Data Library (`lseg-data`):
- Automatically connects to desktop.workspace session
- Simpler API, better maintained
- Successfully tested and working

**Run it:**
```bash
cd ceo_narcissism_tool
source .venv/bin/activate
export EIKON_APP_KEY="your_key_here"
python scripts/test_lseg_connection.py
```

### 2. `scripts/test_eikon_connection.py`
Uses the legacy Eikon Data API (`eikon` package):
- May have port detection issues
- Still functional but older API

**Run it:**
```bash
export EIKON_APP_KEY="your_key_here"
python scripts/test_eikon_connection.py
```

### 3. `scripts/test_proxy_direct.py`
Direct HTTP test to verify proxy connectivity:
```bash
python scripts/test_proxy_direct.py
```

## Expected Output (When Working)

When the API is properly connected, you should see:

```
✓ Session opened
✓ Successfully retrieved data!

            Apple (AAPL.O) - Current Quote            
┏━━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━━━┓
┃ Instrument ┃ Price Close ┃ Volume   ┃ Company Name ┃
┡━━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━━━┩
│ AAPL.O     │ 274.11      │ 50409078 │ Apple Inc    │
└────────────┴─────────────┴──────────┴──────────────┘
```

## Next Steps

✅ **Connection working!** Basic data retrieval is successful.

### Important Note About Earnings Call Transcripts

⚠️ **Transcripts may not be available via the Workspace API directly.** According to LSEG documentation:
- Workspace APIs generally do **not** allow bulk-download of earnings call transcripts
- Transcripts are often delivered via other products/services:
  - Knowledge Direct / StreetEvents V2
  - DSS/RKD (Data & Analytics)
  - Other licensed Refinitiv transcript products

### Options for Getting Transcripts

1. **Check your entitlements** - Verify if you have access to transcript products via API
2. **Manual export** - Export transcripts from Workspace UI and process as files
3. **RavenPack** - If you have access, check if it includes transcript content
4. **Third-party sources** - For research prototypes, consider other transcript sources

### Once You Have Transcripts

1. **Parse transcripts** - Extract CEO segments (prepared remarks vs Q&A)
2. **Score with narcissism tool** - Use the existing scoring pipeline
3. **Build dataset** - Create CEO-quarter or CEO-year aggregations

## API Key

Your Refinitiv API key: `703a2b075a814cdfa8dc9a064fdf8bc4ff07f7ff`

**Note:** Keep this key secure and don't commit it to version control.

## Troubleshooting

### "Port number was not identified"
- **Solution:** Enable API in Eikon Desktop (Tools → API → Enable API)
- Restart Eikon Desktop if needed

### "Set app_key is mandatory first"
- **Solution:** Make sure `ek.set_app_key()` is called before other operations

### "Connection refused" or "Cannot connect"
- **Solution:** Ensure Eikon Desktop is running and you're logged in
- Check that the proxy port (9000 or 9001) is accessible

### Port detection issues
- The script now automatically detects and sets port 9001
- If you know your port is different, you can modify `EIKON_PORTS` in the test script

## References

- [Eikon Data API Documentation](https://developers.refinitiv.com/en/api-catalog/eikon/eikon-data-api)
- [Eikon Python Library on PyPI](https://pypi.org/project/eikon/)

