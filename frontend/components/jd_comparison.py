import html
from typing import Any, Dict, Optional

import streamlit as st
from frontend.components.ui import render_section_header


def display_jd_comparison(jd_comparison: Optional[Dict[str, Any]]) -> None:
    if not jd_comparison:
        return  # caller decides whether to render the section at all

    render_section_header("Job Description Alignment", "Keyword coverage and semantic similarity")

    match_pct = float(jd_comparison.get("match_percentage", 0))
    semantic = float(jd_comparison.get("semantic_similarity", 0))
    matched = jd_comparison.get("matched_keywords", []) or []
    missing = jd_comparison.get("missing_keywords", []) or []
    gap = jd_comparison.get("skills_gap", []) or []

    top_l, top_r = st.columns(2)
    with top_l:
        st.metric("Match Percentage", f"{match_pct:.0f}%")
        st.progress(min(max(match_pct / 100.0, 0.0), 1.0))
        st.metric("Semantic Similarity", f"{semantic * 100:.0f}%")
        st.progress(min(max(semantic, 0.0), 1.0))

    with top_r:
        pills = "".join(
            f'<span class="ui-pill ui-pill-blue">{html.escape(str(kw))}</span>'
            for kw in matched[:15]
        )
        body = f'<div class="ui-pill-list">{pills}</div>' if pills else '<p class="ui-card-desc">No keywords matched yet.</p>'
        st.markdown(
            f"""
            <div class="ui-card" style="height: 100%;">
                <div class="ui-card-title">Matched Keywords</div>
                {body}
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
    bot_l, bot_r = st.columns(2)
    with bot_l:
        missing_pills = "".join(
            f'<span class="ui-pill ui-pill-pink">{html.escape(str(kw))}</span>'
            for kw in missing[:10]
        )
        body = f'<div class="ui-pill-list">{missing_pills}</div>' if missing_pills else '<p class="ui-card-desc">All key terms are present.</p>'
        st.markdown(
            f"""
            <div class="ui-card" style="height: 100%;">
                <div class="ui-card-title">Missing Keywords</div>
                {body}
            </div>
            """,
            unsafe_allow_html=True,
        )

    with bot_r:
        gap_pills = "".join(
            f'<span class="ui-pill">{html.escape(str(skill))}</span>'
            for skill in gap[:10]
        )
        body = f'<div class="ui-pill-list">{gap_pills}</div>' if gap_pills else '<p class="ui-card-desc">No significant skills gap detected.</p>'
        st.markdown(
            f"""
            <div class="ui-card" style="height: 100%;">
                <div class="ui-card-title">Skills Gap</div>
                {body}
            </div>
            """,
            unsafe_allow_html=True,
        )
