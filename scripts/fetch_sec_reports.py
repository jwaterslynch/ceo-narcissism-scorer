import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Tuple

import requests
from bs4 import BeautifulSoup


SEC_TICKER_MAP_URL = "https://www.sec.gov/files/company_tickers.json"
SEC_SUBMISSIONS_URL = "https://data.sec.gov/submissions/CIK{cik}.json"
SEC_ATOM_FEED_URL = "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={cik}&type={form}&dateb=&owner=exclude&count=1&output=atom"
SEC_ARCHIVES_BASE = "https://www.sec.gov/Archives/edgar/data"


def build_user_agent(email: str) -> str:
    return f"Academic research (narcissism scorer) contact: {email}"


def http_get(url: str, user_agent: str, timeout: int = 60, retries: int = 3, delay: int = 5) -> requests.Response:
    # SEC requires specific headers - match curl behavior
    headers = {
        "User-Agent": user_agent,
        "Accept": "*/*",
        "Accept-Encoding": "gzip, deflate",
    }
    
    # Add small delay to avoid rate limiting
    import time
    time.sleep(0.5)
    
    for attempt in range(retries):
        try:
            r = requests.get(url, headers=headers, timeout=timeout)
            r.raise_for_status()
            return r
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 503 and attempt < retries - 1:
                print(f"503 error, retrying in {delay} seconds... (attempt {attempt + 1}/{retries})")
                time.sleep(delay)
                continue
            raise
    raise requests.exceptions.HTTPError("Max retries exceeded")


def load_ticker_to_cik(user_agent: str, cache_path: Path) -> dict:
    if cache_path.exists():
        return json.loads(cache_path.read_text(encoding="utf-8"))

    r = http_get(SEC_TICKER_MAP_URL, user_agent=user_agent)
    data = r.json()

    mapping = {}
    for _, v in data.items():
        ticker = v.get("ticker", "").upper()
        cik = str(v.get("cik_str", "")).zfill(10)
        if ticker and cik:
            mapping[ticker] = cik

    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(mapping, indent=2), encoding="utf-8")
    return mapping


def find_latest_filing_from_atom(atom_xml: str, form: str) -> Optional[Tuple[str, str]]:
    """Parse ATOM feed to find latest filing."""
    from xml.etree import ElementTree as ET
    
    try:
        root = ET.fromstring(atom_xml)
        # Find namespace
        ns = {'atom': 'http://www.w3.org/2005/Atom'}
        
        # Find first entry with matching form type
        for entry in root.findall('.//atom:entry', ns):
            category = entry.find('.//atom:category[@term="' + form + '"]', ns)
            if category is not None:
                content = entry.find('.//atom:content', ns)
                if content is not None:
                    accession_elem = content.find('.//accession-number')
                    filing_href_elem = content.find('.//filing-href')
                    
                    if accession_elem is not None and filing_href_elem is not None:
                        accession = accession_elem.text
                        filing_href = filing_href_elem.text
                        # Extract primary document from index href
                        # Index href format: .../ACCESSION-index.htm
                        # Primary doc is usually the first .htm or .txt in the index
                        return accession, None  # We'll get primary doc from index page
        return None
    except Exception as e:
        print(f"Error parsing ATOM feed: {e}")
        return None


def find_latest_filing(submissions: dict, form: str) -> Optional[Tuple[str, str]]:
    """Try to find filing from submissions JSON (legacy method)."""
    if not submissions:
        return None
    recent = submissions.get("filings", {}).get("recent", {})
    forms = recent.get("form", [])
    accessions = recent.get("accessionNumber", [])
    primary_docs = recent.get("primaryDocument", [])

    for f, acc, doc in zip(forms, accessions, primary_docs):
        if f == form:
            return acc, doc
    return None


def accession_no_dashes(acc: str) -> str:
    return acc.replace("-", "")


def cik_no_leading_zeros(cik: str) -> str:
    return str(int(cik))


def filing_url(cik: str, accession: str, primary_doc: str) -> str:
    cik_int = cik_no_leading_zeros(cik)
    acc_nodash = accession_no_dashes(accession)
    return f"{SEC_ARCHIVES_BASE}/{cik_int}/{acc_nodash}/{primary_doc}"


def strip_html_to_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    text = soup.get_text(separator=" ")
    text = re.sub(r"\s+", " ", text).strip()
    return text


@dataclass
class FetchResult:
    ticker: str
    cik: str
    form: str
    accession: str
    primary_doc: str
    url: str
    html_path: Path
    text_path: Path
    chars: int


def fetch_sec_filing(
    ticker: str,
    form: str,
    out_dir: Path,
    user_agent: str,
    ticker_cache: Path,
) -> FetchResult:
    ticker = ticker.upper()
    mapping = load_ticker_to_cik(user_agent=user_agent, cache_path=ticker_cache)

    if ticker not in mapping:
        raise RuntimeError(f"Ticker not found in SEC mapping: {ticker}")

    cik = mapping[ticker]
    
    # Try ATOM feed first (more reliable)
    atom_url = SEC_ATOM_FEED_URL.format(cik=cik, form=form)
    try:
        atom_response = http_get(atom_url, user_agent=user_agent, retries=2, delay=2)
        found = find_latest_filing_from_atom(atom_response.text, form=form)
        if found:
            accession, primary_doc = found
            # Get primary doc from index page
            cik_int = cik_no_leading_zeros(cik)
            acc_nodash = accession_no_dashes(accession)
            index_url = f"{SEC_ARCHIVES_BASE}/{cik_int}/{acc_nodash}/{accession}-index.htm"
            index_html = http_get(index_url, user_agent=user_agent, retries=2, delay=2).text
            # Parse index to find primary document
            soup = BeautifulSoup(index_html, "html.parser")
            # Look for the main document link (usually first .htm file with ticker name or form type)
            primary_doc = None
            for link in soup.find_all('a', href=True):
                href = link.get('href', '')
                # Extract filename from href (could be relative or absolute)
                if href.startswith('/ix?doc='):
                    # SEC uses /ix?doc= format
                    doc_path = href.split('doc=')[1].split('&')[0] if 'doc=' in href else href
                    filename = doc_path.split('/')[-1] if '/' in doc_path else doc_path
                elif href.startswith('/Archives/'):
                    filename = href.split('/')[-1]
                else:
                    filename = href.split('/')[-1] if '/' in href else href
                
                # Look for main filing (usually has form type in name or is first .htm)
                if filename and (filename.endswith('.htm') or filename.endswith('.txt')):
                    # Prefer files with form type or ticker in name, or first one
                    if form.lower().replace('-', '') in filename.lower() or ticker.lower() in filename.lower():
                        primary_doc = filename
                        break
                    elif primary_doc is None:
                        primary_doc = filename  # Keep first as fallback
            
            if not primary_doc:
                # Default fallback - try common patterns
                primary_doc = f"{ticker.lower()}-{form.lower()}.htm"
        else:
            raise RuntimeError(f"No filing found in ATOM feed")
    except Exception as e:
        # Fallback to submissions endpoint (may fail with 403)
        print(f"ATOM feed failed: {e}, trying submissions endpoint...")
        try:
            submissions_url = SEC_SUBMISSIONS_URL.format(cik=cik)
            submissions = http_get(submissions_url, user_agent=user_agent, retries=2, delay=2).json()
            found = find_latest_filing(submissions, form=form)
            if not found:
                raise RuntimeError(f"No recent filing found for {ticker} form={form}")
            accession, primary_doc = found
        except Exception as e2:
            raise RuntimeError(f"Both ATOM and submissions endpoints failed. ATOM: {e}, Submissions: {e2}")
    url = filing_url(cik, accession, primary_doc)

    out_dir.mkdir(parents=True, exist_ok=True)
    base = out_dir / ticker / form / accession_no_dashes(accession)
    base.mkdir(parents=True, exist_ok=True)

    html_path = base / "filing.html"
    text_path = base / "filing.txt"

    html = http_get(url, user_agent=user_agent).text
    html_path.write_text(html, encoding="utf-8")

    text = strip_html_to_text(html)
    text_path.write_text(text, encoding="utf-8")

    return FetchResult(
        ticker=ticker,
        cik=cik,
        form=form,
        accession=accession,
        primary_doc=primary_doc,
        url=url,
        html_path=html_path,
        text_path=text_path,
        chars=len(text),
    )


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("ticker", help="Ticker, e.g., AAPL")
    p.add_argument("form", help="SEC form type, e.g., 10-K or 10-Q")
    p.add_argument("--out", default="data/raw/sec", help="Output directory")
    p.add_argument("--email", required=True, help="Your email for SEC User-Agent")
    args = p.parse_args()

    out_dir = Path(args.out)
    ticker_cache = Path("data/cache/sec_ticker_map.json")

    try:
        res = fetch_sec_filing(
            ticker=args.ticker,
            form=args.form,
            out_dir=out_dir,
            user_agent=build_user_agent(args.email),
            ticker_cache=ticker_cache,
        )
        print(f"Fetched {res.ticker} {res.form}")
        print(f"URL: {res.url}")
        print(f"Saved HTML: {res.html_path}")
        print(f"Saved TXT:  {res.text_path}")
        print(f"Text chars: {res.chars}")
        return 0
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
