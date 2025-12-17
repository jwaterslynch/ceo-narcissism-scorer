"""
Test script to search for earnings call data through Eikon/Refinitiv APIs.
Tests various approaches to find earnings call transcripts or related data.
"""
from __future__ import annotations

import os
import lseg.data as ld
import eikon as ek
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table
import pandas as pd

console = Console()

# Load environment variables
load_dotenv()

REFINITIV_API_KEY = os.environ.get("EIKON_APP_KEY") or os.environ.get("REFINITIV_APP_KEY") or "703a2b075a814cdfa8dc9a064fdf8bc4ff07f7ff"


def test_earnings_call_fields():
    """Test if there are fields related to earnings calls in get_data."""
    console.print("[bold blue]Testing earnings call related fields...[/bold blue]\n")
    
    try:
        ld.open_session(name="desktop.workspace")
        
        # Test company: Apple
        console.print("[cyan]Testing with Apple (AAPL.O)...[/cyan]")
        
        # Try various field patterns that might relate to earnings calls
        test_fields = [
            'TR.EarningsCallDate',
            'TR.EarningsCallTranscript',
            'TR.Events',
            'TR.CorporateEvents',
            'TR.EarningsDate',
            'TR.EarningsAnnouncementDate',
            'TR.CompanyEvents',
        ]
        
        # Try to get data with these fields
        for field in test_fields:
            try:
                console.print(f"  Trying field: {field}")
                data = ld.get_data(
                    universe=['AAPL.O'],
                    fields=[field]
                )
                if data is not None and not data.empty:
                    console.print(f"    [green]✓ Field exists![/green]")
                    console.print(f"    {data.head()}")
                else:
                    console.print(f"    [yellow]  Field not available or empty[/yellow]")
            except Exception as e:
                console.print(f"    [red]  Error: {str(e)[:100]}[/red]")
        
        ld.close_session()
        
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        try:
            ld.close_session()
        except:
            pass


def test_news_for_earnings():
    """Test news API for earnings call related content."""
    console.print("\n[bold blue]Testing news API for earnings call content...[/bold blue]\n")
    
    try:
        ld.open_session(name="desktop.workspace")
        
        # Check news module
        if hasattr(ld, 'news'):
            console.print("[cyan]News module available, checking methods...[/cyan]")
            news_methods = [m for m in dir(ld.news) if not m.startswith('_')]
            console.print(f"Available methods: {news_methods}")
            
            # Try to get news headlines related to earnings
            try:
                console.print("\n[cyan]Trying to get news headlines for Apple...[/cyan]")
                # This is a placeholder - actual API may differ
                console.print("[yellow]Note: Need to check actual news API syntax[/yellow]")
            except Exception as e:
                console.print(f"[red]Error accessing news: {e}[/red]")
        
        ld.close_session()
        
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        try:
            ld.close_session()
        except:
            pass


def test_eikon_news_api():
    """Test the legacy Eikon news API."""
    console.print("\n[bold blue]Testing Eikon news API...[/bold blue]\n")
    
    try:
        ek.set_app_key(REFINITIV_API_KEY)
        ek.set_port_number(9001)
        
        # Try to get news headlines
        console.print("[cyan]Getting news headlines for Apple (AAPL.O)...[/cyan]")
        df = ek.get_news_headlines("R:AAPL.O", count=10)
        
        if df is not None and not df.empty:
            console.print("[green]✓ Successfully retrieved news headlines![/green]\n")
            console.print(df.head(10))
            
            # Check if any headlines mention earnings
            if 'headline' in df.columns:
                earnings_related = df[df['headline'].str.contains('earnings|call|transcript', case=False, na=False)]
                if not earnings_related.empty:
                    console.print("\n[green]✓ Found earnings-related headlines![/green]")
                    console.print(earnings_related[['headline', 'date']].head())
        else:
            console.print("[yellow]No news headlines returned[/yellow]")
            
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


def test_events_search():
    """Test if we can search for corporate events."""
    console.print("\n[bold blue]Testing corporate events search...[/bold blue]\n")
    
    try:
        ld.open_session(name="desktop.workspace")
        
        # Try to get corporate events data
        console.print("[cyan]Trying to find corporate events fields...[/cyan]")
        
        # Test with various event-related field patterns
        event_fields = [
            'TR.CompanyEvents',
            'TR.CorporateEvents',
            'TR.Events',
            'TR.EarningsEvents',
        ]
        
        for field in event_fields:
            try:
                data = ld.get_data(
                    universe=['AAPL.O'],
                    fields=[field]
                )
                if data is not None and not data.empty:
                    console.print(f"[green]✓ Found field: {field}[/green]")
                    console.print(data.head())
            except Exception as e:
                pass  # Field doesn't exist
        
        ld.close_session()
        
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        try:
            ld.close_session()
        except:
            pass


def search_field_documentation():
    """Provide guidance on finding fields."""
    console.print("\n[bold blue]Field Discovery Tips:[/bold blue]\n")
    console.print("1. In Eikon Desktop, use the field browser to search for 'earnings' or 'transcript'")
    console.print("2. Check Refinitiv DataScope Select (DSS) for transcript products")
    console.print("3. Earnings call transcripts are typically accessed via:")
    console.print("   - Advanced Events Search (ADVEV) in Eikon UI")
    console.print("   - StreetEvents / Knowledge Direct products (if licensed)")
    console.print("   - Manual export from Eikon UI")
    console.print("\n[yellow]Note:[/yellow] Standard Eikon Data API does not support transcript downloads.")


if __name__ == "__main__":
    console.print("[bold]Earnings Call Data Search Test[/bold]\n")
    console.print("[cyan]Testing various approaches to find earnings call data...[/cyan]\n")
    
    # Test different approaches
    test_earnings_call_fields()
    test_news_for_earnings()
    test_eikon_news_api()
    test_events_search()
    search_field_documentation()
    
    console.print("\n[bold]Summary:[/bold]")
    console.print("If transcripts are not available via API, you may need to:")
    console.print("1. Export transcripts manually from Eikon UI (ADVEV search)")
    console.print("2. Check if you have access to StreetEvents/Knowledge Direct via API")
    console.print("3. Use RavenPack if it includes transcript content")
    console.print("4. Contact Refinitiv support to check your entitlements")

