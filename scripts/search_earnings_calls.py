"""
Search for earnings call related content through Eikon news API.
Tests various search strategies to find earnings calls and transcripts.
"""
from __future__ import annotations

import os
import lseg.data as ld
from datetime import datetime, timedelta
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table
import pandas as pd

console = Console()

# Load environment variables
load_dotenv()


def search_earnings_news(company_ric: str = "AAPL.O", days_back: int = 90):
    """Search for earnings-related news articles."""
    console.print(f"[bold blue]Searching for earnings-related news for {company_ric}...[/bold blue]\n")
    
    try:
        ld.open_session(name="desktop.workspace")
        
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days_back)
        
        # Try various search queries
        search_queries = [
            f"R:{company_ric} AND earnings",
            f"R:{company_ric} AND earnings call",
            f"R:{company_ric} AND transcript",
            f"R:{company_ric} AND conference call",
            f"R:{company_ric} AND quarterly earnings",
        ]
        
        all_results = []
        
        for query in search_queries:
            try:
                console.print(f"[cyan]Searching: {query}[/cyan]")
                headlines = ld.news.get_headlines(
                    query=query,
                    count=20,
                    start=start_date.strftime('%Y-%m-%dT%H:%M:%S'),
                    end=end_date.strftime('%Y-%m-%dT%H:%M:%S'),
                )
                
                if headlines is not None and not headlines.empty:
                    console.print(f"  [green]✓ Found {len(headlines)} results[/green]")
                    all_results.append(headlines)
                else:
                    console.print(f"  [yellow]No results[/yellow]")
                    
            except Exception as e:
                console.print(f"  [red]Error: {str(e)[:100]}[/red]")
        
        # Combine and display results
        if all_results:
            combined = pd.concat(all_results, ignore_index=True)
            # Remove duplicates
            if 'headline' in combined.columns:
                combined = combined.drop_duplicates(subset=['headline'])
            
            console.print(f"\n[green]✓ Total unique results: {len(combined)}[/green]\n")
            
            # Display results
            if not combined.empty:
                table = Table(title="Earnings-Related News")
                table.add_column("Date", style="cyan")
                table.add_column("Headline", style="white")
                
                # Sort by date if available
                if 'date' in combined.columns or 'timestamp' in combined.columns:
                    date_col = 'date' if 'date' in combined.columns else 'timestamp'
                    combined = combined.sort_values(date_col, ascending=False)
                
                for idx, row in combined.head(15).iterrows():
                    headline = str(row.get('headline', 'N/A'))[:100]
                    date = str(row.get('date', row.get('timestamp', 'N/A')))[:20]
                    table.add_row(date, headline)
                
                console.print(table)
                
                # Check for transcript mentions
                transcript_mentions = combined[
                    combined['headline'].str.contains('transcript', case=False, na=False)
                ] if 'headline' in combined.columns else pd.DataFrame()
                
                if not transcript_mentions.empty:
                    console.print(f"\n[green]✓ Found {len(transcript_mentions)} headlines mentioning 'transcript'![/green]")
                    for idx, row in transcript_mentions.head(5).iterrows():
                        console.print(f"  - {row.get('headline', 'N/A')[:80]}")
        
        ld.close_session()
        return all_results
        
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        import traceback
        console.print(traceback.format_exc())
        try:
            ld.close_session()
        except:
            pass
        return []


def check_earnings_dates(company_ric: str = "AAPL.O"):
    """Check if we can find earnings announcement dates."""
    console.print(f"\n[bold blue]Checking for earnings announcement dates for {company_ric}...[/bold blue]\n")
    
    try:
        ld.open_session(name="desktop.workspace")
        
        # Try to get earnings date fields
        try:
            data = ld.get_data(
                universe=[company_ric],
                fields=['TR.EarningsAnnouncementDate', 'TR.EarningsDate', 'TR.NextEarningsDate']
            )
            
            if data is not None and not data.empty:
                console.print("[green]✓ Found earnings date information![/green]")
                console.print(data)
            else:
                console.print("[yellow]Earnings date fields not available or empty[/yellow]")
        except Exception as e:
            console.print(f"[yellow]Could not retrieve earnings dates: {str(e)[:100]}[/yellow]")
        
        ld.close_session()
        
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        try:
            ld.close_session()
        except:
            pass


def main():
    """Main search function."""
    console.print("[bold]Earnings Call Search via Eikon News API[/bold]\n")
    
    # Search for Apple earnings calls
    results = search_earnings_news("AAPL.O", days_back=180)
    
    # Try other companies
    console.print("\n[bold]Trying other companies...[/bold]\n")
    for ric in ["MSFT.O", "GOOGL.O"]:
        try:
            search_earnings_news(ric, days_back=90)
        except:
            pass
    
    # Check earnings dates
    check_earnings_dates("AAPL.O")
    
    console.print("\n[bold]Summary:[/bold]")
    console.print("The news API can find earnings-related articles and announcements,")
    console.print("but full transcripts are typically accessed via:")
    console.print("1. Eikon UI: Type 'ADVEV' → Earnings Conference Call → Transcripts")
    console.print("2. StreetEvents/Knowledge Direct (if licensed)")
    console.print("3. Manual export from Eikon UI")


if __name__ == "__main__":
    main()

