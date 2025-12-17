from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple

from .types import Match


@dataclass
class TrieNode:
    children: Dict[str, "TrieNode"] = field(default_factory=dict)
    # map canonical phrase -> components
    endings: Dict[str, Set[str]] = field(default_factory=dict)


class PhraseTrie:
    def __init__(self) -> None:
        self.root = TrieNode()

    def add(self, tokens: List[str], phrase: str, component: str) -> None:
        if not tokens:
            return
        node = self.root
        for t in tokens:
            node = node.children.setdefault(t, TrieNode())
        canon = phrase
        if canon not in node.endings:
            node.endings[canon] = set()
        node.endings[canon].add(component)

    def find_matches(
        self,
        tokens: List[str],
        greedy_longest: bool = True,
        allow_overlapping: bool = False,
    ) -> List[Match]:
        """Find phrase matches in a token stream.

        Defaults:
        - greedy_longest=True: at each start position, take the longest match found.
        - allow_overlapping=False: once a match is taken, advance the cursor to the end of the match.
        """
        matches: List[Match] = []
        i = 0
        n = len(tokens)

        while i < n:
            node = self.root
            j = i
            chosen: Optional[Tuple[int, Dict[str, Set[str]]]] = None  # (end, endings)

            while j < n:
                t = tokens[j]
                if t not in node.children:
                    break
                node = node.children[t]
                j += 1
                if node.endings:
                    chosen = (j, node.endings)
                    if not greedy_longest:
                        break

            if chosen is None:
                i += 1
                continue

            end_idx, endings = chosen
            for phrase, comps in endings.items():
                matches.append(Match(start=i, end=end_idx, phrase=phrase, components=set(comps)))

            if allow_overlapping:
                i += 1
            else:
                i = end_idx

        return matches
