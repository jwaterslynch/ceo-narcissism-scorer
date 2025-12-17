"""
Direct test of Eikon proxy connection using HTTP requests.
"""
from __future__ import annotations

import requests
import json
from rich.console import Console

console = Console()

# Test direct connection to Eikon proxy
def test_proxy_direct(port: int = 9001):
    """Test direct HTTP connection to Eikon proxy."""
    console.print(f"[bold blue]Testing direct connection to Eikon proxy on port {port}...[/bold blue]")
    
    base_url = f"http://127.0.0.1:{port}"
    
    # Try the handshake endpoint
    handshake_url = f"{base_url}/api/handshake"
    
    try:
        console.print(f"Attempting handshake at: {handshake_url}")
        response = requests.get(handshake_url, timeout=5)
        console.print(f"[green]✓ Proxy responded with status: {response.status_code}[/green]")
        console.print(f"Response: {response.text[:200]}")
        return True
    except requests.exceptions.ConnectionError:
        console.print(f"[red]✗ Cannot connect to proxy on port {port}[/red]")
        console.print("[yellow]Make sure Eikon Desktop is running and API is enabled[/yellow]")
        return False
    except Exception as e:
        console.print(f"[yellow]Unexpected response: {e}[/yellow]")
        return False


def test_api_endpoint(port: int = 9001):
    """Test if we can reach API endpoints."""
    base_url = f"http://127.0.0.1:{port}"
    
    # Try a simple data endpoint (this might not work without proper auth, but tests connectivity)
    test_url = f"{base_url}/api/data"
    
    try:
        console.print(f"\n[bold blue]Testing API endpoint: {test_url}[/bold blue]")
        # This will likely fail without proper authentication, but tests if proxy is responding
        response = requests.get(test_url, timeout=5)
        console.print(f"Status: {response.status_code}")
        console.print(f"Response: {response.text[:200]}")
    except Exception as e:
        console.print(f"[yellow]Endpoint test: {e}[/yellow]")
        console.print("[cyan]This is expected - we're just testing connectivity[/cyan]")


if __name__ == "__main__":
    console.print("[bold]Direct Eikon Proxy Connection Test[/bold]\n")
    
    # Test common ports
    for port in [9001, 9000, 8080]:
        if test_proxy_direct(port):
            test_api_endpoint(port)
            break
    else:
        console.print("\n[red]Could not connect to Eikon proxy on any common port[/red]")
        console.print("\n[yellow]Please ensure:[/yellow]")
        console.print("1. Eikon Desktop is running")
        console.print("2. In Eikon Desktop: Tools > API > Enable API")
        console.print("3. You are logged into Eikon Desktop")

