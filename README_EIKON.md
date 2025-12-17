# Quick Start: Refinitiv Eikon/Workspace API

## Setup (One Time)

1. **Ensure Workspace/Eikon Desktop is running and logged in**

2. **Set your API key as an environment variable:**
   ```bash
   export EIKON_APP_KEY="your_app_key_here"
   ```
   
   Or create a `.env` file in the project root:
   ```
   EIKON_APP_KEY=your_app_key_here
   ```

3. **Test the connection:**
   ```bash
   cd ceo_narcissism_tool
   source .venv/bin/activate
   python scripts/test_lseg_connection.py
   ```

## How It Works

- Workspace/Eikon runs a **local Data API proxy** (typically port 9000/9001)
- Python libraries connect to this proxy, **not** the desktop UI
- The proxy must be running (which happens automatically when Workspace/Eikon is open)

## Libraries Available

### ✅ LSEG Data Library (Recommended)
```python
import lseg.data as ld

ld.open_session(name="desktop.workspace")
data = ld.get_data(universe=['AAPL.O'], fields=['TR.PriceClose'])
print(data.data.df)
ld.close_session()
```

### Eikon Data API (Legacy)
```python
import eikon as ek

ek.set_app_key(os.environ["EIKON_APP_KEY"])
df, err = ek.get_data(['AAPL.O'], ['TR.PriceClose'])
print(df)
```

## About Earnings Call Transcripts

⚠️ **Important:** Earnings call transcripts are typically **not available** via the standard Workspace API endpoints. You may need to:
- Use a licensed transcript product (Knowledge Direct, StreetEvents, etc.)
- Export transcripts manually from Workspace UI
- Use RavenPack or other third-party sources

See `docs/EIKON_SETUP.md` for more details.

