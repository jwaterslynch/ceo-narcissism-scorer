"""
Batch score multiple companies' SEC filings for comparison.
"""
import argparse
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from scripts.fetch_and_score import main as fetch_and_score_main


def batch_score(tickers: list[str], form: str, email: str, neg_scope: int = 6):
    """Score multiple companies and collect results."""
    results = []
    
    for ticker in tickers:
        print(f"\n{'='*60}")
        print(f"Processing {ticker} {form}...")
        print(f"{'='*60}\n")
        
        # Build args for fetch_and_score
        sys.argv = [
            "fetch_and_score.py",
            "report",
            ticker,
            "--form", form,
            "--email", email,
            "--neg-scope", str(neg_scope),
        ]
        
        try:
            exit_code = fetch_and_score_main()
            if exit_code == 0:
                results.append((ticker, "SUCCESS"))
            else:
                results.append((ticker, "ERROR"))
        except Exception as e:
            print(f"ERROR processing {ticker}: {e}")
            results.append((ticker, f"ERROR: {e}"))
    
    # Summary
    print(f"\n{'='*60}")
    print("BATCH SUMMARY")
    print(f"{'='*60}")
    for ticker, status in results:
        print(f"{ticker:6s} : {status}")
    
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Batch score multiple companies")
    parser.add_argument("--tickers", nargs="+", required=True, help="List of tickers")
    parser.add_argument("--form", default="10-K", help="SEC form type")
    parser.add_argument("--email", required=True, help="Email for SEC User-Agent")
    parser.add_argument("--neg-scope", type=int, default=6, help="Negation scope")
    
    args = parser.parse_args()
    
    batch_score(args.tickers, args.form, args.email, args.neg_scope)

