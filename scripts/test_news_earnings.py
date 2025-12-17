"""
Test script to search for earnings call related content through the news API.
"""
from __future__ import annotations

import os
import lseg.data as ld
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table
import pandas as pd

console = Console()

# Load environment variables
load_dotenv()


def test_earnings_news():
    """Test news API for earnings call related headlines."""
    console.print("[bold blue]Testing News API for Earnings Call Content...[/bold blue]\n")
    
    try:
        ld.open_session(name="desktop.workspace")
        
        # Get news headlines for Apple
        console.print("[cyan]Getting news headlines for Apple (AAPL.O)...[/cyan]")
        
        try:
            headlines = ld.news.get_headlines(
                query="R:AAPL.O",
                count=20
            )
            
            if headlines is not None:
                if hasattr(headlines, 'data') and hasattr(headlines.data, 'df'):
                    df = headlines.data.df
                elif isinstance(headlines, pd.DataFrame):
                    df = headlines
                else:
                    df = pd.DataFrame(headlines) if headlines else pd.DataFrame()
                
                if not df.empty:
                    console.print(f"[green]✓ Retrieved {len(df)} news headlines[/green]\n")
                    
                    # Display first few headlines
                    if 'headline' in df.columns:
                        console.print("[bold]Sample Headlines:[/bold]")
                        for idx, row in df.head(10).iterrows():
                            headline = row.get('headline', 'N/A')
                            date = row.get('date', row.get('timestamp', 'N/A'))
                            console.print(f"  [{date}] {headline[:80]}...")
                        
                        # Search for earnings-related headlines
                        console.print("\n[bold]Searching for earnings-related headlines...[/bold]")
                        earnings_keywords = ['earnings', 'call', 'transcript', 'conference', 'quarterly', 'Q1', 'Q2', 'Q3', 'Q4']
                        
                        earnings_related = df[
                            df['headline'].str.contains('|'.join(earnings_keywords), case=False, na=False)
                        ] if 'headline' in df.columns else pd.DataFrame()
                        
                        if not earnings_related.empty:
                            console.print(f"[green]✓ Found {len(earnings_related)} earnings-related headlines![/green]\n")
                            for idx, row in earnings_related.head(5).iterrows():
                                headline = row.get('headline', 'N/A')
                                date = row.get('date', row.get('timestamp', 'N/A'))
                                console.print(f"  [{date}] {headline}")
                        else:
                            console.print("[yellow]No earnings-related headlines found in recent news[/yellow]")
                    else:
                        console.print(f"[cyan]Available columns: {list(df.columns)}[/cyan]")
                        console.print(df.head())
                else:
                    console.print("[yellow]No headlines returned[/yellow]")
            else:
                console.print("[yellow]No headlines data returned[/yellow]")
                
        except Exception as e:
            console.print(f"[red]Error getting headlines: {e}[/red]")
            console.print("[yellow]Trying alternative syntax...[/yellow]")
            
            # Try alternative approach
            try:
                headlines = ld.news.get_headlines("AAPL.O", count=10)
                console.print(f"[green]Alternative syntax worked![/green]")
                console.print(headlines)
            except Exception as e2:
                console.print(f"[red]Alternative also failed: {e2}[/red]")
        
        ld.close_session()
        
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        import traceback
        console.print(traceback.format_exc())
        try:
            ld.close_session()
        except:
            pass


def test_news_story():
    """Test if we can get full news stories (which might include transcripts)."""
    console.print("\n[bold blue]Testing News Story Retrieval...[/bold blue]\n")
    
    try:
        ld.open_session(name="desktop.workspace")
        
        # First get a headline ID
        console.print("[cyan]Getting a news headline first...[/cyan]")
        headlines = ld.news.get_headlines(query="R:AAPL.O", count=1)
        
        if headlines is not None:
            if hasattr(headlines, 'data') and hasattr(headlines.data, 'df'):
                df = headlines.data.df
            elif isinstance(headlines, pd.DataFrame):
                df = headlines
            else:
                df = pd.DataFrame()
            
            if not df.empty and 'storyId' in df.columns:
                story_id = df.iloc[0]['storyId']
                console.print(f"[cyan]Retrieving story ID: {story_id}[/cyan]")
                
                try:
                    story = ld.news.get_story(story_id)
                    if story:
                        console.print("[green]✓ Retrieved news story[/green]")
                        # Check if it's a transcript
                        if hasattr(story, 'body') or hasattr(story, 'text'):
                            text = getattr(story, 'body', getattr(story, 'text', ''))
                            if 'transcript' in text.lower() or 'earnings call' in text.lower():
                                console.print("[green]✓ Story appears to be earnings-related![/green]")
                                console.print(f"Preview: {text[:200]}...")
                except Exception as e:
                    console.print(f"[yellow]Could not retrieve story: {e}[/yellow]")
            else:
                console.print("[yellow]No story ID found in headlines[/yellow]")
        
        ld.close_session()
        
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        try:
            ld.close_session()
        except:
            pass


if __name__ == "__main__":
    console.print("[bold]Earnings Call News Search Test[/bold]\n")
    
    test_earnings_news()
    test_news_story()
    
    console.print("\n[bold]Summary:[/bold]")
    console.print("The news API can help find earnings-related news articles,")
    console.print("but full transcripts are typically not available via standard API.")
    console.print("\nFor actual transcripts, you may need to:")
    console.print("1. Use Eikon UI: ADVEV → Earnings Conference Call → Transcripts")
    console.print("2. Check if StreetEvents/Knowledge Direct is available via API")
    console.print("3. Export transcripts manually and process as text files")

