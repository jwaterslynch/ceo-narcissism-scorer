from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from collections import Counter, defaultdict

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from narc_score.lexicon import load_narcissism_lexicon, load_negators
from narc_score.scoring import score_text
from narc_score.types import ScoreConfig


@st.cache_data
def _load_resources():
    lex_path = Path("data/lexicon/Narcissim.xlsx")
    neg_path = Path("data/lexicon/negators.txt")
    narc = load_narcissism_lexicon(lex_path)
    neg = load_negators(neg_path) if neg_path.exists() else None
    return narc, neg


st.set_page_config(page_title="Narcissism lexicon scorer", layout="wide")
st.title("Narcissism lexicon scorer (prototype)")

st.markdown(
    """This is a quick UI for testing a dictionary-based scorer.
It outputs an overall index (sum of per-dimension rates per 1,000 tokens) plus the dimension breakdown."""
)

narc_lex, neg_lex = _load_resources()

col1, col2 = st.columns([2, 1])

with col1:
    text = st.text_area("Paste text to score", height=280)
    uploaded = st.file_uploader("Or upload a .txt file", type=["txt", "md", "html", "htm"])

with col2:
    neg_scope = st.number_input("Negation scope (tokens)", min_value=0, max_value=20, value=3, step=1)
    show_matches = st.checkbox("Show matched phrases", value=True)

if uploaded is not None:
    raw = uploaded.read()
    try:
        text = raw.decode("utf-8", errors="ignore")
    except Exception:
        text = str(raw)

if text and text.strip():
    cfg = ScoreConfig(negation_scope_tokens=int(neg_scope))
    result, used_matches, _ = score_text(
        doc_id="input",
        text=text,
        narcissism_lexicon=narc_lex,
        negators=neg_lex,
        config=cfg,
    )

    st.subheader("Overall score")
    st.metric("Overall rate per 1,000 tokens", f"{result.overall_rate_per_1000:.3f}")
    st.caption(f"Total tokens: {result.total_tokens}")

    # Dimension table
    dim_rows = []
    for comp in narc_lex.components:
        dim_rows.append(
            {
                "dimension": comp,
                "count": result.component_counts.get(comp, 0),
                "rate_per_1000": result.component_rates_per_1000.get(comp, 0.0),
            }
        )
    dim_df = pd.DataFrame(dim_rows).sort_values("rate_per_1000", ascending=False)

    st.subheader("Dimension breakdown")
    st.dataframe(dim_df, use_container_width=True, hide_index=True)

    # Bar chart (matplotlib; no custom colours)
    fig, ax = plt.subplots()
    ax.bar(dim_df["dimension"], dim_df["rate_per_1000"])
    ax.set_ylabel("Rate per 1,000 tokens")
    ax.set_xlabel("Dimension")
    ax.tick_params(axis="x", rotation=45)
    st.pyplot(fig)

    if show_matches:
        st.subheader("Top matched phrases")
        c = Counter([m.phrase for m in used_matches])
        top = c.most_common(40)
        if top:
            match_df = pd.DataFrame(top, columns=["phrase", "count"])
            st.dataframe(match_df, use_container_width=True, hide_index=True)
        else:
            st.write("No matches found.")
else:
    st.info("Paste or upload some text to see the score.")
