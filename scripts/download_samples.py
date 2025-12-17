from __future__ import annotations

import json
from pathlib import Path

from narc_score.io_utils import read_text_from_url


def main() -> None:
    """Download a few public web pages into local text files for ad-hoc testing.

    Notes:
    - Treat this as convenience for small-scale debugging only.
    - For any large-scale collection, use your licensed data sources and comply with terms of use.
    """
    sources = json.loads(Path("data/sample_sources.json").read_text(encoding="utf-8"))
    out_dir = Path("data/sample_texts/downloaded")
    out_dir.mkdir(parents=True, exist_ok=True)

    groups = [
        ("low_candidate_sources", "low"),
        ("medium_candidate_sources", "medium"),
        ("high_candidate_sources", "high"),
        ("earnings_call_transcript_examples", "transcript"),
    ]

    for key, prefix in groups:
        for idx, item in enumerate(sources.get(key, []), start=1):
            url = item["url"]
            label = item.get("label", f"{prefix}_{idx}")
            text = read_text_from_url(url)
            fname = f"{prefix}_{idx:02d}.txt"
            (out_dir / fname).write_text(text, encoding="utf-8")
            print(f"Saved {fname}: {label}")

    print(f"Done. Files in: {out_dir}")


if __name__ == "__main__":
    main()
