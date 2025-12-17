from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
from typing import Dict, List, Set

import pandas as pd

from .matcher import PhraseTrie
from .preprocess import tokenise_phrase


@dataclass(frozen=True)
class NarcissismLexicon:
    components: List[str]
    trie: PhraseTrie


@dataclass(frozen=True)
class NegatorLexicon:
    trie: PhraseTrie


def _canon_phrase_from_tokens(tokens: List[str]) -> str:
    return " ".join(tokens)


def load_narcissism_lexicon(xlsx_path: Path) -> NarcissismLexicon:
    """Load narcissism lexicon from an Excel file with one column per dimension."""
    df = pd.read_excel(xlsx_path)
    components = [str(c) for c in df.columns]
    trie = PhraseTrie()

    for comp in components:
        col = df[comp]
        for raw in col.dropna().astype(str).tolist():
            raw = raw.strip()
            if not raw:
                continue
            toks = tokenise_phrase(raw)
            if not toks:
                continue
            canon = _canon_phrase_from_tokens(toks)
            trie.add(tokens=toks, phrase=canon, component=comp)

    return NarcissismLexicon(components=components, trie=trie)


_QUOTED_RE = re.compile(r"'([^']+)'\s*,|\"([^\"]+)\"\s*,")  # crude but works for our file


def load_negators(negators_path: Path) -> NegatorLexicon:
    """Load negation cues.

    Supports either:
    - a simple newline-separated list of phrases, or
    - a Python snippet defining a set called `negators = {...}`.
    """
    text = negators_path.read_text(encoding="utf-8", errors="ignore")

    phrases: List[str] = []

    if "negators" in text and "{" in text and "}" in text:
        # Extract quoted strings from a Python set literal.
        # This is intentionally pragmatic, not a full parser.
        # Accept both single and double quotes.
        for m in re.finditer(r"'([^']+)'|\"([^\"]+)\"", text):
            s = m.group(1) or m.group(2)
            if s:
                phrases.append(s.strip())
    else:
        for line in text.splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            phrases.append(line)

    trie = PhraseTrie()
    for p in phrases:
        toks = tokenise_phrase(p)
        if not toks:
            continue
        canon = _canon_phrase_from_tokens(toks)
        trie.add(tokens=toks, phrase=canon, component="NEGATOR")

    return NegatorLexicon(trie=trie)
