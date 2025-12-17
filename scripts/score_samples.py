from pathlib import Path

from narc_score.lexicon import load_narcissism_lexicon, load_negators
from narc_score.io_utils import read_text_from_path
from narc_score.scoring import score_text, min_max_scale_to_0_10
from narc_score.types import ScoreConfig

import pandas as pd


def main() -> None:
    lex = load_narcissism_lexicon(Path("data/lexicon/Narcissim.xlsx"))
    neg = load_negators(Path("data/lexicon/negators.txt"))
    cfg = ScoreConfig(negation_scope_tokens=3)

    rows = []
    for p in sorted(Path("data/sample_texts").glob("*.txt")):
        txt = read_text_from_path(p)
        res, _, _ = score_text(
            doc_id=p.name,
            text=txt,
            narcissism_lexicon=lex,
            negators=neg,
            config=cfg,
        )
        rows.append({"doc_id": res.doc_id, "overall_rate_per_1000": res.overall_rate_per_1000, **res.component_counts})

    df = pd.DataFrame(rows)
    df["score_0_10"] = min_max_scale_to_0_10(df["overall_rate_per_1000"].tolist())

    out = Path("outputs/sample_scores.csv")
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
