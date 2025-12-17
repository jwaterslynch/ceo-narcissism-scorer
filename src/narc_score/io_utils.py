from __future__ import annotations

from pathlib import Path
from typing import Optional
import re

import requests
from bs4 import BeautifulSoup


def _html_to_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    # Drop scripts/styles
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    text = soup.get_text(" ")
    # Normalise whitespace
    text = re.sub(r"\s+", " ", text).strip()
    return text


def read_text_from_path(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix in {".txt", ".md"}:
        return path.read_text(encoding="utf-8", errors="ignore")
    if suffix in {".html", ".htm"}:
        html = path.read_text(encoding="utf-8", errors="ignore")
        return _html_to_text(html)
    raise ValueError(f"Unsupported file type: {suffix}. Use .txt/.md/.html for now.")


def read_text_from_url(url: str, timeout_s: int = 20) -> str:
    resp = requests.get(url, timeout=timeout_s, headers={"User-Agent": "narc-score/0.1"})
    resp.raise_for_status()
    content_type = resp.headers.get("content-type", "").lower()
    body = resp.text
    if "html" in content_type or body.lstrip().startswith("<"):
        return _html_to_text(body)
    return body
