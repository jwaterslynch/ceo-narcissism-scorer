from pathlib import Path

from narc_score.lexicon import load_narcissism_lexicon, load_negators
from narc_score.scoring import score_text
from narc_score.types import ScoreConfig


def test_smoke_scores_nonempty_text():
    lex = load_narcissism_lexicon(Path("data/lexicon/Narcissim.xlsx"))
    neg = load_negators(Path("data/lexicon/negators.txt"))
    cfg = ScoreConfig(negation_scope_tokens=3)

    text = "We are proud to be the market leader and number one provider."
    result, used, _ = score_text(
        doc_id="x",
        text=text,
        narcissism_lexicon=lex,
        negators=neg,
        config=cfg,
    )
    assert result.total_tokens > 0
    assert result.overall_rate_per_1000 >= 0.0
    assert len(used) >= 0
