from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Set, Tuple


@dataclass(frozen=True)
class Match:
    start: int
    end: int  # exclusive token index
    phrase: str
    components: Set[str]


@dataclass(frozen=True)
class ScoreConfig:
    negation_scope_tokens: int = 3
    allow_overlapping_matches: bool = False
    greedy_longest_match: bool = True


@dataclass
class ScoreResult:
    doc_id: str
    total_tokens: int
    component_counts: Dict[str, int]
    component_rates_per_1000: Dict[str, float]
    overall_rate_per_1000: float
    score_0_10: float | None = None
