from __future__ import annotations

from typing import Dict, List, Optional, Sequence, Tuple

from .types import ScoreConfig, ScoreResult, Match
from .preprocess import tokenise
from .lexicon import NarcissismLexicon, NegatorLexicon


def _is_negated(match: Match, neg_matches: List[Match], scope_tokens: int) -> bool:
    if scope_tokens <= 0:
        return False
    # Check whether a negator ends within N tokens before the match starts.
    for nm in neg_matches:
        if nm.end <= match.start and (match.start - nm.end) <= scope_tokens:
            return True
    return False


def score_text(
    *,
    doc_id: str,
    text: str,
    narcissism_lexicon: NarcissismLexicon,
    negators: Optional[NegatorLexicon] = None,
    config: ScoreConfig = ScoreConfig(),
) -> Tuple[ScoreResult, List[Match], List[Match]]:
    """Score a document and return (result, used_matches, negator_matches)."""
    tokens = tokenise(text)
    total_tokens = len(tokens)

    comp_counts: Dict[str, int] = {c: 0 for c in narcissism_lexicon.components}

    # Find negators first
    neg_matches: List[Match] = []
    if negators is not None:
        neg_matches = negators.trie.find_matches(
            tokens,
            greedy_longest=True,
            allow_overlapping=True,
        )

    all_narc_matches = narcissism_lexicon.trie.find_matches(
        tokens,
        greedy_longest=config.greedy_longest_match,
        allow_overlapping=config.allow_overlapping_matches,
    )

    used_matches: List[Match] = []
    for m in all_narc_matches:
        if negators is not None and _is_negated(m, neg_matches, config.negation_scope_tokens):
            continue
        used_matches.append(m)
        for comp in m.components:
            if comp in comp_counts:
                comp_counts[comp] += 1

    # Rates per 1,000 tokens
    comp_rates: Dict[str, float] = {}
    if total_tokens > 0:
        for comp, cnt in comp_counts.items():
            comp_rates[comp] = 1000.0 * cnt / total_tokens
    else:
        for comp in comp_counts:
            comp_rates[comp] = 0.0

    overall_rate = sum(comp_rates.values())

    result = ScoreResult(
        doc_id=doc_id,
        total_tokens=total_tokens,
        component_counts=comp_counts,
        component_rates_per_1000=comp_rates,
        overall_rate_per_1000=overall_rate,
        score_0_10=None,
    )
    return result, used_matches, neg_matches


def min_max_scale_to_0_10(values: Sequence[float]) -> List[float]:
    if not values:
        return []
    vmin = min(values)
    vmax = max(values)
    if vmax == vmin:
        return [5.0 for _ in values]
    return [10.0 * (v - vmin) / (vmax - vmin) for v in values]
