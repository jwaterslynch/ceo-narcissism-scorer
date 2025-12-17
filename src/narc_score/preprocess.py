from __future__ import annotations

import re
from typing import List


_TOKEN_RE = re.compile(r"[A-Za-z0-9]+(?:[-'][A-Za-z0-9]+)*")


def normalise_text(text: str) -> str:
    # Basic normalisation for consistent matching
    text = text.replace("\u2019", "'").replace("\u2018", "'")
    text = text.replace("\u201c", '"').replace("\u201d", '"')
    text = text.replace("\u2013", "-").replace("\u2014", "-")
    text = text.replace("\xa0", " ")
    return text.lower()


def tokenise(text: str) -> List[str]:
    text = normalise_text(text)
    return _TOKEN_RE.findall(text)


def tokenise_phrase(phrase: str) -> List[str]:
    phrase = normalise_text(phrase.strip())
    return _TOKEN_RE.findall(phrase)
