"""
Compare scores across multiple companies from JSON output files.
"""
import json
import sys
from pathlib import Path
from rich.console import Console
from rich.table import Table

console = Console()


def load_scores(score_dir: Path) -> dict:
    """Load all score JSON files."""
    scores = {}
    
    for json_file in score_dir.glob("*.json"):
        try:
            data = json.loads(json_file.read_text(encoding="utf-8"))
            # Extract ticker from filename (format: TICKER_FORM_ACCESSION.json)
            parts = json_file.stem.split("_")
            ticker = parts[0] if parts else "unknown"
            scores[ticker] = data
        except Exception as e:
            console.print(f"[yellow]Warning: Could not load {json_file}: {e}[/yellow]")
    
    return scores


def create_comparison_table(scores: dict) -> Table:
    """Create a comparison table of scores."""
    table = Table(title="Narcissism Score Comparison (per 1,000 tokens)")
    
    table.add_column("Ticker", style="cyan", justify="right")
    table.add_column("Overall", justify="right", style="bold")
    table.add_column("Authority", justify="right")
    table.add_column("Superiority", justify="right")
    table.add_column("Exhibitionism", justify="right")
    table.add_column("Vanity", justify="right")
    table.add_column("Self-suff", justify="right")
    table.add_column("Entitlement", justify="right")
    table.add_column("Exploit", justify="right")
    table.add_column("Tokens", justify="right")
    
    # Sort by overall score
    sorted_scores = sorted(
        scores.items(),
        key=lambda x: x[1].get("overall_rate_per_1000", 0),
        reverse=True
    )
    
    for ticker, data in sorted_scores:
        overall = data.get("overall_rate_per_1000", 0)
        rates = data.get("component_rates_per_1000", {})
        tokens = data.get("total_tokens", 0)
        
        table.add_row(
            ticker,
            f"{overall:.3f}",
            f"{rates.get('Authority', 0):.3f}",
            f"{rates.get('Superiority', 0):.3f}",
            f"{rates.get('Exhibitionism', 0):.3f}",
            f"{rates.get('Vanity', 0):.3f}",
            f"{rates.get('Self-sufficiency', 0):.3f}",
            f"{rates.get('Entitlement', 0):.3f}",
            f"{rates.get('Exploitativeness', 0):.3f}",
            f"{tokens:,}",
        )
    
    return table


def analyze_dimensions(scores: dict):
    """Analyze which dimensions drive differences."""
    console.print("\n[bold blue]Dimension Analysis[/bold blue]\n")
    
    # Collect all dimension scores
    dimensions = ["Authority", "Superiority", "Exhibitionism", "Vanity", 
                  "Self-sufficiency", "Entitlement", "Exploitativeness"]
    
    dim_stats = {}
    for dim in dimensions:
        values = []
        for ticker, data in scores.items():
            rates = data.get("component_rates_per_1000", {})
            values.append(rates.get(dim, 0))
        
        if values:
            dim_stats[dim] = {
                "min": min(values),
                "max": max(values),
                "avg": sum(values) / len(values),
                "range": max(values) - min(values),
            }
    
    # Sort by range (which dimensions vary most)
    sorted_dims = sorted(dim_stats.items(), key=lambda x: x[1]["range"], reverse=True)
    
    table = Table(title="Dimension Variability")
    table.add_column("Dimension", style="cyan")
    table.add_column("Min", justify="right")
    table.add_column("Max", justify="right")
    table.add_column("Avg", justify="right")
    table.add_column("Range", justify="right", style="bold")
    
    for dim, stats in sorted_dims:
        table.add_row(
            dim,
            f"{stats['min']:.3f}",
            f"{stats['max']:.3f}",
            f"{stats['avg']:.3f}",
            f"{stats['range']:.3f}",
        )
    
    console.print(table)


def main():
    if len(sys.argv) < 2:
        score_dir = Path("outputs/sec_scored")
    else:
        score_dir = Path(sys.argv[1])
    
    if not score_dir.exists():
        console.print(f"[red]Error: Score directory not found: {score_dir}[/red]")
        console.print(f"[yellow]Run: python scripts/fetch_and_score.py report TICKER --form 10-K --email YOUR_EMAIL[/yellow]")
        return 1
    
    scores = load_scores(score_dir)
    
    if not scores:
        console.print(f"[yellow]No score files found in {score_dir}[/yellow]")
        return 1
    
    console.print(f"[green]Loaded scores for {len(scores)} companies[/green]\n")
    
    # Show comparison table
    table = create_comparison_table(scores)
    console.print(table)
    
    # Analyze dimensions
    analyze_dimensions(scores)
    
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

