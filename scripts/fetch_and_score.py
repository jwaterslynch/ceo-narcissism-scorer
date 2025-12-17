import argparse
import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from narc_score.lexicon import load_narcissism_lexicon, load_negators
from narc_score.types import ScoreConfig
from narc_score.scoring import score_text, min_max_scale_to_0_10

# Import fetch_sec_reports functions
sys.path.insert(0, str(Path(__file__).parent))
from fetch_sec_reports import fetch_sec_filing, build_user_agent


def load_lexicons() -> tuple:
    narc_path = Path("data/lexicon/Narcissim.xlsx")
    neg_path = Path("data/lexicon/negators.txt")
    if not narc_path.exists():
        raise RuntimeError(f"Missing lexicon: {narc_path}")
    if not neg_path.exists():
        raise RuntimeError(f"Missing negators: {neg_path}")
    narc = load_narcissism_lexicon(narc_path)
    neg = load_negators(neg_path)
    return narc, neg


def score_local_text(doc_id: str, text: str, neg_scope: int) -> dict:
    narc, neg = load_lexicons()
    cfg = ScoreConfig(negation_scope_tokens=neg_scope)
    result, used, neg_used = score_text(
        doc_id=doc_id,
        text=text,
        narcissism_lexicon=narc,
        negators=neg,
        config=cfg,
    )
    out = {
        "doc_id": doc_id,
        "total_tokens": result.total_tokens,
        "overall_rate_per_1000": result.overall_rate_per_1000,
        "component_counts": result.component_counts,
        "component_rates_per_1000": result.component_rates_per_1000,
        "matches_count": len(used),
    }
    return out


def main() -> int:
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="mode", required=True)

    p_report = sub.add_parser("report")
    p_report.add_argument("ticker", help="Ticker, e.g., AAPL")
    p_report.add_argument("--form", default="10-K", help="10-K or 10-Q")
    p_report.add_argument("--email", required=True, help="Your email for SEC User-Agent")
    p_report.add_argument("--neg-scope", type=int, default=6, help="Negation scope tokens")
    p_report.add_argument("--out", default="outputs/sec_scored", help="Output folder")

    args = p.parse_args()

    if args.mode == "report":
        try:
            res = fetch_sec_filing(
                ticker=args.ticker,
                form=args.form,
                out_dir=Path("data/raw/sec"),
                user_agent=build_user_agent(args.email),
                ticker_cache=Path("data/cache/sec_ticker_map.json"),
            )
            text = res.text_path.read_text(encoding="utf-8")
            scored = score_local_text(
                doc_id=f"{args.ticker}_{args.form}_{res.accession.replace('-','')}",
                text=text,
                neg_scope=args.neg_scope,
            )

            out_dir = Path(args.out)
            out_dir.mkdir(parents=True, exist_ok=True)
            out_path = out_dir / f"{args.ticker}_{args.form}_{res.accession.replace('-','')}.json"
            import json
            out_path.write_text(json.dumps(scored, indent=2), encoding="utf-8")

            print(f"Wrote: {out_path}")
            print(f"Overall rate per 1,000 tokens: {scored['overall_rate_per_1000']:.3f}")
            return 0
        except Exception as e:
            print(f"ERROR: {e}", file=sys.stderr)
            return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
