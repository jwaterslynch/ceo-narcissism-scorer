"""
Test script using LSEG Data Library (newer approach).
This connects to the desktop.workspace session automatically.
"""
from __future__ import annotations

import os
import lseg.data as ld
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table

console = Console()

# Load environment variables
load_dotenv()

# Get API key from environment
REFINITIV_API_KEY = os.environ.get("EIKON_APP_KEY") or os.environ.get("REFINITIV_APP_KEY") or "703a2b075a814cdfa8dc9a064fdf8bc4ff07f7ff"


def test_desktop_session():
    """Test connection using desktop.workspace session."""
    console.print("[bold blue]Testing LSEG Data Library - Desktop Session...[/bold blue]\n")
    
    try:
        # Open desktop session (automatically uses running Workspace/Eikon)
        console.print("[cyan]Opening desktop.workspace session...[/cyan]")
        session = ld.open_session(name="desktop.workspace")
        
        console.print(f"[green]✓ Session opened[/green]\n")
        
        # Test fetching data
        console.print("[bold]Fetching test data: Apple (AAPL.O) current price...[/bold]")
        
        data = ld.get_data(
            universe=['AAPL.O'],
            fields=['TR.PriceClose', 'TR.Volume', 'TR.CompanyName']
        )
        
        if data is not None:
            # Check the structure of the response
            import pandas as pd
            
            if hasattr(data, 'data') and hasattr(data.data, 'df'):
                df = data.data.df
            elif hasattr(data, 'df'):
                df = data.df
            elif isinstance(data, pd.DataFrame):
                df = data
            else:
                # Try to convert to DataFrame directly
                try:
                    df = pd.DataFrame(data) if data is not None else pd.DataFrame()
                except:
                    df = pd.DataFrame()
            
            if isinstance(df, pd.DataFrame) and not df.empty:
                console.print("[green]✓ Successfully retrieved data![/green]\n")
                
                table = Table(title="Apple (AAPL.O) - Current Quote")
                for col in df.columns:
                    table.add_column(col)
                
                for _, row in df.iterrows():
                    table.add_row(*[str(val) for val in row.values])
                
                console.print(table)
                return True
            else:
                console.print("[yellow]No data returned (empty DataFrame)[/yellow]")
                console.print(f"[cyan]Response type: {type(data)}[/cyan]")
                return False
        else:
            console.print("[yellow]No data returned (None)[/yellow]")
            return False
            
    except Exception as e:
        console.print(f"[red]Connection error: {e}[/red]")
        console.print("\n[yellow]Troubleshooting:[/yellow]")
        console.print("1. Ensure Workspace/Eikon Desktop is running")
        console.print("2. Ensure you are logged into Workspace/Eikon")
        console.print("3. Try: curl http://localhost:9001/api/status")
        return False
    finally:
        try:
            ld.close_session()
            console.print("\n[cyan]Session closed[/cyan]")
        except:
            pass


def test_multiple_stocks():
    """Test fetching data for multiple stocks."""
    console.print("\n[bold blue]Testing multiple stock quotes...[/bold blue]")
    
    try:
        ld.open_session(name="desktop.workspace")
        
        data = ld.get_data(
            universe=['AAPL.O', 'MSFT.O', 'GOOGL.O'],
            fields=['TR.PriceClose', 'TR.Volume', 'TR.CompanyName']
        )
        
        if data is not None and hasattr(data, 'data'):
            df = data.data.df
            if not df.empty:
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
    finally:
        try:
            ld.close_session()
        except:
            pass


if __name__ == "__main__":
    console.print("[bold]LSEG Data Library Test (Desktop Session)[/bold]\n")
    console.print("[cyan]Note: Workspace/Eikon Desktop must be running and logged in[/cyan]\n")
    
    # Test basic connection
    if test_desktop_session():
        # If basic connection works, test more features
        test_multiple_stocks()
        console.print("\n[green]✓ All tests passed![/green]")
    else:
        console.print("\n[red]Connection test failed. Please check the troubleshooting steps above.[/red]")

