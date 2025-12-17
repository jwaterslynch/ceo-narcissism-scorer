from __future__ import annotations

import json
from pathlib import Path
from typing import Optional, List

import typer
from rich.console import Console
from rich.table import Table
import pandas as pd

from .lexicon import load_narcissism_lexicon, load_negators
from .io_utils import read_text_from_path, read_text_from_url
from .scoring import score_text, min_max_scale_to_0_10
from .types import ScoreConfig

app = typer.Typer(add_completion=False)
console = Console()


def _default_lexicon_path() -> Path:
    return Path("data/lexicon/Narcissim.xlsx")


def _default_negators_path() -> Path:
    return Path("data/lexicon/negators.txt")


@app.command()
def score(
    input: str = typer.Option(..., help="Path to a .txt/.md/.html file OR a URL."),
    doc_id: Optional[str] = typer.Option(None, help="Optional document id for outputs."),
    lexicon_path: Path = typer.Option(_default_lexicon_path(), exists=True, help="Path to Narcissim.xlsx"),
    negators_path: Optional[Path] = typer.Option(_default_negators_path(), help="Path to negators list"),
    negation_scope_tokens: int = typer.Option(3, help="Negation scope in tokens before a matched phrase"),
    output_json: Optional[Path] = typer.Option(None, help="Write result JSON to this path"),
) -> None:
    narc_lex = load_narcissism_lexicon(lexicon_path)
    neg_lex = load_negators(negators_path) if (negators_path is not None and negators_path.exists()) else None

    if input.startswith("http://") or input.startswith("https://"):
        text = read_text_from_url(input)
        resolved_id = doc_id or input
    else:
        p = Path(input)
        text = read_text_from_path(p)
        resolved_id = doc_id or p.name

    cfg = ScoreConfig(negation_scope_tokens=negation_scope_tokens)
    result, _, _ = score_text(
        doc_id=resolved_id,
        text=text,
        narcissism_lexicon=narc_lex,
        negators=neg_lex,
        config=cfg,
    )

    table = Table(title=f"Narcissism lexicon score: {result.doc_id}")
    table.add_column("Dimension")
    table.add_column("Count", justify="right")
    table.add_column("Rate/1k tokens", justify="right")
    for comp in narc_lex.components:
        table.add_row(
            comp,
            str(result.component_counts.get(comp, 0)),
            f"{result.component_rates_per_1000.get(comp, 0.0):.3f}",
        )
    table.add_row("OVERALL", "", f"{result.overall_rate_per_1000:.3f}")
    console.print(table)

    if output_json is not None:
        output_json.parent.mkdir(parents=True, exist_ok=True)
        output_json.write_text(json.dumps(result.__dict__, indent=2), encoding="utf-8")
        console.print(f"Wrote: {output_json}")


@app.command()
def batch(
    input: Path = typer.Option(..., exists=True, file_okay=False, dir_okay=True, help="Directory of text files"),
    output: Path = typer.Option(..., help="CSV output path"),
    lexicon_path: Path = typer.Option(_default_lexicon_path(), exists=True, help="Path to Narcissim.xlsx"),
    negators_path: Optional[Path] = typer.Option(_default_negators_path(), help="Path to negators list"),
    negation_scope_tokens: int = typer.Option(3, help="Negation scope in tokens before a matched phrase"),
    scale_0_10: bool = typer.Option(False, help="Add min-max scaled 0-10 score across the batch"),
) -> None:
    narc_lex = load_narcissism_lexicon(lexicon_path)
    neg_lex = load_negators(negators_path) if (negators_path is not None and negators_path.exists()) else None
    cfg = ScoreConfig(negation_scope_tokens=negation_scope_tokens)

    rows: List[dict] = []
    for p in sorted(input.glob("**/*")):
        if p.is_dir():
            continue
        if p.suffix.lower() not in {".txt", ".md", ".html", ".htm"}:
            continue
        text = read_text_from_path(p)
        result, _, _ = score_text(
            doc_id=p.name,
            text=text,
            narcissism_lexicon=narc_lex,
            negators=neg_lex,
            config=cfg,
        )
        row = {
            "doc_id": result.doc_id,
            "total_tokens": result.total_tokens,
            "overall_rate_per_1000": result.overall_rate_per_1000,
        }
        for comp in narc_lex.components:
            row[f"count_{comp}"] = result.component_counts.get(comp, 0)
            row[f"rate_{comp}_per_1000"] = result.component_rates_per_1000.get(comp, 0.0)
        rows.append(row)

    df = pd.DataFrame(rows)
    if scale_0_10 and not df.empty:
        df["score_0_10"] = min_max_scale_to_0_10(df["overall_rate_per_1000"].tolist())

    output.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output, index=False)
    console.print(f"Wrote: {output} ({len(df)} rows)")
