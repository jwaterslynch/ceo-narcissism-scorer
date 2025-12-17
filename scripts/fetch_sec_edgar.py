"""
Fetch company reports (10-K, 10-Q) from SEC EDGAR API.
Free, official source for US public company filings.
"""
from __future__ import annotations

import requests
import json
import time
from pathlib import Path
from typing import Optional
from rich.console import Console
from rich.table import Table
import pandas as pd

console = Console()

# SEC requires a User-Agent header
SEC_HEADERS = {
    "User-Agent": "Research Project (contact@example.com)",
    "Accept-Encoding": "gzip, deflate",
    "Host": "data.sec.gov"
}


def get_company_cik(ticker: str) -> Optional[str]:
    """Get CIK (Central Index Key) for a ticker symbol."""
    # SEC company tickers mapping (simplified - in production, use official mapping)
    # For now, we'll use the ticker directly and let SEC API handle it
    return ticker.upper()


def get_company_filings(cik: str, form_type: str = "10-K") -> Optional[dict]:
    """Get filing history for a company from SEC EDGAR."""
    url = f"https://data.sec.gov/submissions/CIK{cik.zfill(10)}.json"
    
    try:
        response = requests.get(url, headers=SEC_HEADERS)
        response.raise_for_status()
        data = response.json()
        
        # Extract recent filings of specified type
        filings = data.get('filings', {}).get('recent', {})
        forms = filings.get('form', [])
        accession_numbers = filings.get('accessionNumber', [])
        filing_dates = filings.get('filingDate', [])
        
        # Find matching forms
        matching_filings = []
        for i, form in enumerate(forms):
            if form_type.upper() in form.upper():
                matching_filings.append({
                    'form': form,
                    'accession_number': accession_numbers[i],
                    'filing_date': filing_dates[i],
                    'cik': cik
                })
        
        return {
            'company_name': data.get('name', 'Unknown'),
            'cik': cik,
            'filings': matching_filings[:5]  # Most recent 5
        }
        
    except Exception as e:
        console.print(f"[red]Error fetching filings: {e}[/red]")
        return None


def download_filing_text(cik: str, accession_number: str, form_type: str) -> Optional[str]:
    """Download the text content of a filing."""
    # Convert accession number format: 0001234567-12-000001 -> 000123456712000001
    accession_no_digits = accession_number.replace('-', '')
    
    # SEC filing URL pattern
    url = f"https://www.sec.gov/cgi-bin/viewer?action=view&cik={cik}&accession_number={accession_number}&xbrl_type=v"
    
    # Alternative: try to get the actual filing document
    # Most filings are in HTML format
    filing_url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession_no_digits}/{accession_number}.txt"
    
    try:
        response = requests.get(filing_url, headers=SEC_HEADERS)
        response.raise_for_status()
        return response.text
    except:
        # Try HTML viewer
        try:
            response = requests.get(url, headers=SEC_HEADERS)
            response.raise_for_status()
            return response.text
        except Exception as e:
            console.print(f"[yellow]Could not download filing: {e}[/yellow]")
            return None


def fetch_company_report(ticker: str, form_type: str = "10-K", save_dir: Optional[Path] = None) -> Optional[dict]:
    """Fetch a company report from SEC EDGAR."""
    console.print(f"[bold blue]Fetching {form_type} for {ticker}...[/bold blue]\n")
    
    # Get CIK (simplified - in production use proper ticker-to-CIK mapping)
    cik = get_company_cik(ticker)
    
    # Get filing history
    filing_info = get_company_filings(cik, form_type)
    
    if not filing_info or not filing_info['filings']:
        console.print(f"[yellow]No {form_type} filings found for {ticker}[/yellow]")
        return None
    
    console.print(f"[green]✓ Found {len(filing_info['filings'])} {form_type} filing(s)[/green]")
    console.print(f"Company: {filing_info['company_name']}\n")
    
    # Get most recent filing
    latest = filing_info['filings'][0]
    console.print(f"[cyan]Downloading most recent filing: {latest['filing_date']}[/cyan]")
    
    text_content = download_filing_text(
        filing_info['cik'],
        latest['accession_number'],
        form_type
    )
    
    if text_content:
        console.print(f"[green]✓ Downloaded filing ({len(text_content)} chars)[/green]")
        
        # Save if directory provided
        if save_dir:
            save_dir.mkdir(parents=True, exist_ok=True)
            filename = f"{ticker}_{form_type}_{latest['filing_date']}.txt"
            filepath = save_dir / filename
            filepath.write_text(text_content, encoding='utf-8')
            console.print(f"[green]✓ Saved to: {filepath}[/green]")
        
        return {
            'ticker': ticker,
            'company_name': filing_info['company_name'],
            'form_type': form_type,
            'filing_date': latest['filing_date'],
            'accession_number': latest['accession_number'],
            'content': text_content,
            'filepath': str(save_dir / filename) if save_dir else None
        }
    else:
        console.print("[red]Failed to download filing content[/red]")
        return None


def main():
    """Test SEC EDGAR fetching."""
    console.print("[bold]SEC EDGAR Company Reports Fetcher[/bold]\n")
    
    # Test with a few companies
    test_companies = ["AAPL", "MSFT", "GOOGL"]
    save_dir = Path("data/raw/sec_reports")
    
    results = []
    for ticker in test_companies:
        result = fetch_company_report(ticker, form_type="10-K", save_dir=save_dir)
        if result:
            results.append(result)
        time.sleep(0.5)  # Be respectful to SEC servers
    
    if results:
        console.print(f"\n[green]✓ Successfully fetched {len(results)} reports[/green]")
        console.print("\n[bold]Summary:[/bold]")
        table = Table()
        table.add_column("Ticker")
        table.add_column("Company")
        table.add_column("Filing Date")
        table.add_column("Size (chars)")
        
        for r in results:
            table.add_row(
                r['ticker'],
                r['company_name'][:30],
                r['filing_date'],
                str(len(r['content']))
            )
        console.print(table)
    else:
        console.print("\n[yellow]No reports fetched[/yellow]")


if __name__ == "__main__":
    main()

