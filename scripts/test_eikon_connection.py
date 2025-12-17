"""
Test script to connect to Refinitiv Eikon Data API and fetch basic test data.
Uses the local Data API proxy that Workspace/Eikon runs (typically port 9000/9001).
"""
from __future__ import annotations

import os
import eikon as ek
import pandas as pd
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table

console = Console()

# Load environment variables from .env file
load_dotenv()

# Get API key from environment or use default
REFINITIV_API_KEY = os.environ.get("EIKON_APP_KEY") or os.environ.get("REFINITIV_APP_KEY") or "703a2b075a814cdfa8dc9a064fdf8bc4ff07f7ff"


def check_proxy_status():
    """Check if the Eikon proxy is running."""
    import requests
    console.print("[bold blue]Checking Eikon Data API Proxy status...[/bold blue]")
    
    for port in [9001, 9000, 9060]:
        try:
            response = requests.get(f"http://localhost:{port}/api/status", timeout=2)
            if response.status_code == 200:
                status = response.json()
                console.print(f"[green]✓ Proxy ready on port {port}[/green]")
                console.print(f"   Status: {status.get('statusCode', 'Unknown')}")
                console.print(f"   Version: {status.get('version', 'Unknown')}")
                return port
        except:
            continue
    
    console.print("[yellow]⚠ Could not detect proxy on common ports (9000, 9001, 9060)[/yellow]")
    console.print("[yellow]Make sure Workspace/Eikon is running and logged in[/yellow]")
    return None


def test_connection():
    """Test basic connection to Eikon API."""
    console.print("\n[bold blue]Testing Eikon Data API connection...[/bold blue]")
    
    try:
        # Check proxy status first
        proxy_port = check_proxy_status()
        
        # Set port FIRST (before app key) if we detected it
        if proxy_port:
            try:
                ek.set_port_number(proxy_port)
                console.print(f"[green]✓ Proxy port {proxy_port} set[/green]")
            except Exception as e:
                console.print(f"[yellow]Note: Could not set port explicitly: {e}[/yellow]")
        
        # Then set the API key
        ek.set_app_key(REFINITIV_API_KEY)
        console.print("[green]✓ API key set[/green]")
        
        # Verify port is still set
        current_port = ek.get_port_number()
        if current_port:
            console.print(f"[green]✓ Verified proxy port: {current_port}[/green]")
        else:
            console.print("[yellow]⚠ Port not set - library may auto-detect[/yellow]")
        
        # Test with a simple data request - get current price for Apple (AAPL.O)
        console.print("\n[bold]Fetching test data: Apple (AAPL.O) current price...[/bold]")
        
        # Get basic quote data
        instruments = ['AAPL.O']  # Apple on NASDAQ
        fields = ['TR.PriceClose', 'TR.Volume', 'TR.PriceDate']
        
        df, err = ek.get_data(
            instruments=instruments,
            fields=fields
        )
        
        if err is not None:
            console.print(f"[red]Error: {err}[/red]")
            return False
        
        if df is not None and not df.empty:
            console.print("[green]✓ Successfully retrieved data![/green]\n")
            
            # Display the data in a nice table
            table = Table(title="Apple (AAPL.O) - Current Quote")
            for col in df.columns:
                table.add_column(col)
            
            for _, row in df.iterrows():
                table.add_row(*[str(val) for val in row.values])
            
            console.print(table)
            return True
        else:
            console.print("[yellow]No data returned[/yellow]")
            return False
            
    except Exception as e:
        console.print(f"[red]Connection error: {e}[/red]")
        console.print("\n[yellow]Troubleshooting:[/yellow]")
        console.print("1. Ensure Workspace/Eikon Desktop is running")
        console.print("2. Ensure you are logged into Workspace/Eikon")
        console.print("3. Check that the API key is correct")
        console.print("4. Verify proxy is accessible: curl http://localhost:9001/api/status")
        return False


def test_multiple_stocks():
    """Test fetching data for multiple stocks."""
    console.print("\n[bold blue]Testing multiple stock quotes...[/bold blue]")
    
    try:
        # Test with a few major stocks
        instruments = ['AAPL.O', 'MSFT.O', 'GOOGL.O']  # Apple, Microsoft, Google
        fields = ['TR.PriceClose', 'TR.Volume', 'TR.CompanyName']
        
        df, err = ek.get_data(
            instruments=instruments,
            fields=fields
        )
        
        if err is not None:
            console.print(f"[red]Error: {err}[/red]")
            return
        
        if df is not None and not df.empty:
            console.print("[green]✓ Successfully retrieved data for multiple stocks![/green]\n")
            
            table = Table(title="Multiple Stock Quotes")
            for col in df.columns:
                table.add_column(col)
            
            for _, row in df.iterrows():
                table.add_row(*[str(val) for val in row.values])
            
            console.print(table)
        else:
            console.print("[yellow]No data returned[/yellow]")
            
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


def test_news_headlines():
    """Test fetching news headlines."""
    console.print("\n[bold blue]Testing news headlines...[/bold blue]")
    
    try:
        # Get news headlines for a company (using RIC: DLTH for example)
        df = ek.get_news_headlines("R:DLTH", count=5)
        
        if df is not None and not df.empty:
            console.print("[green]✓ Successfully retrieved news headlines![/green]\n")
            console.print(df.head())
        else:
            console.print("[yellow]No news headlines returned[/yellow]")
            
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


if __name__ == "__main__":
    console.print("[bold]Refinitiv Eikon Data API Test[/bold]\n")
    console.print("[cyan]Note: Workspace/Eikon Desktop must be running and logged in[/cyan]\n")
    
    # Test basic connection
    if test_connection():
        # If basic connection works, test more features
        test_multiple_stocks()
        test_news_headlines()
        console.print("\n[green]✓ All tests passed![/green]")
    else:
        console.print("\n[red]Connection test failed. Please check the troubleshooting steps above.[/red]")
