"""
Attempt to retrieve full earnings call transcript content from news stories.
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


def get_transcript_stories(company_ric: str = "AAPL.O", count: int = 5):
    """Get full transcript content from news stories."""
    console.print(f"[bold blue]Retrieving transcript stories for {company_ric}...[/bold blue]\n")
    
    try:
        ld.open_session(name="desktop.workspace")
        
        # Search for transcript headlines
        console.print("[cyan]Searching for transcript headlines...[/cyan]")
        headlines = ld.news.get_headlines(
            query=f"R:{company_ric} AND transcript",
            count=count,
            start=(datetime.now() - timedelta(days=180)).strftime('%Y-%m-%dT%H:%M:%S'),
            end=datetime.now().strftime('%Y-%m-%dT%H:%M:%S'),
        )
        
        if headlines is None or headlines.empty:
            console.print("[yellow]No transcript headlines found[/yellow]")
            ld.close_session()
            return
        
        console.print(f"[green]✓ Found {len(headlines)} transcript headlines[/green]\n")
        
        # Filter for earnings call transcripts
        earnings_transcripts = headlines[
            headlines['headline'].str.contains('earnings call|earnings|Q1|Q2|Q3|Q4', case=False, na=False)
        ] if 'headline' in headlines.columns else headlines
        
        if earnings_transcripts.empty:
            console.print("[yellow]No earnings call transcripts found in results[/yellow]")
            earnings_transcripts = headlines.head(3)  # Try first few anyway
        
        console.print(f"[cyan]Attempting to retrieve {len(earnings_transcripts)} transcript stories...[/cyan]\n")
        
        transcripts_found = []
        
        for idx, row in earnings_transcripts.iterrows():
            headline = row.get('headline', 'N/A')
            story_id = row.get('storyId', row.get('id', None))
            
            if story_id:
                console.print(f"[cyan]Retrieving: {headline[:60]}...[/cyan]")
                console.print(f"  Story ID: {story_id}")
                
                try:
                    story = ld.news.get_story(story_id)
                    
                    if story:
                        # Extract text content
                        text_content = None
                        if hasattr(story, 'body'):
                            text_content = story.body
                        elif hasattr(story, 'text'):
                            text_content = story.text
                        elif hasattr(story, 'content'):
                            text_content = story.content
                        elif isinstance(story, str):
                            text_content = story
                        elif hasattr(story, 'data'):
                            # Try to get DataFrame
                            if hasattr(story.data, 'df'):
                                df = story.data.df
                                if 'body' in df.columns:
                                    text_content = df.iloc[0]['body']
                                elif 'text' in df.columns:
                                    text_content = df.iloc[0]['text']
                        
                        if text_content:
                            # Check if it looks like a transcript
                            text_str = str(text_content)
                            preview = text_str[:500].replace('\n', ' ')
                            
                            console.print(f"  [green]✓ Retrieved story content ({len(text_str)} chars)[/green]")
                            console.print(f"  Preview: {preview}...\n")
                            
                            # Check for transcript indicators
                            transcript_indicators = ['operator', 'analyst', 'question', 'answer', 'ceo', 'cfo', 'executive']
                            has_indicators = any(indicator in text_str.lower() for indicator in transcript_indicators)
                            
                            if has_indicators:
                                console.print(f"  [green]✓ Appears to be a transcript (contains transcript indicators)[/green]\n")
                                transcripts_found.append({
                                    'headline': headline,
                                    'story_id': story_id,
                                    'content': text_str,
                                    'length': len(text_str)
                                })
                            else:
                                console.print(f"  [yellow]⚠ May not be full transcript (no transcript indicators found)[/yellow]\n")
                        else:
                            console.print(f"  [yellow]⚠ Could not extract text content[/yellow]")
                            console.print(f"  Story type: {type(story)}")
                            console.print(f"  Story attributes: {[a for a in dir(story) if not a.startswith('_')][:10]}\n")
                    else:
                        console.print(f"  [yellow]⚠ No story content returned[/yellow]\n")
                        
                except Exception as e:
                    console.print(f"  [red]Error retrieving story: {str(e)[:150]}[/red]\n")
            else:
                console.print(f"  [yellow]⚠ No story ID found[/yellow]\n")
        
        ld.close_session()
        
        # Summary
        console.print(f"\n[bold]Summary:[/bold]")
        if transcripts_found:
            console.print(f"[green]✓ Successfully retrieved {len(transcripts_found)} transcript(s)[/green]")
            console.print("\nTranscript details:")
            for i, t in enumerate(transcripts_found, 1):
                console.print(f"  {i}. {t['headline'][:60]}... ({t['length']} chars)")
        else:
            console.print("[yellow]⚠ No full transcript content retrieved[/yellow]")
            console.print("\nThis could mean:")
            console.print("1. Transcripts are only available as headlines/summaries via news API")
            console.print("2. Full transcripts require different API endpoint or product access")
            console.print("3. Transcripts need to be accessed via Eikon UI (ADVEV search)")
        
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        import traceback
        console.print(traceback.format_exc())
        try:
            ld.close_session()
        except:
            pass


if __name__ == "__main__":
    console.print("[bold]Earnings Call Transcript Content Retrieval Test[/bold]\n")
    
    # Try Apple first
    get_transcript_stories("AAPL.O", count=3)
    
    console.print("\n[bold]Note:[/bold]")
    console.print("If full transcripts are not available via news API, you can:")
    console.print("1. Use Eikon UI: Type 'ADVEV' → Earnings Conference Call → Transcripts")
    console.print("2. Export transcripts manually and save as text files")
    console.print("3. Check if StreetEvents/Knowledge Direct provides API access to transcripts")

