import html
from typing import Any, Dict

import streamlit as st

from frontend.components._helpers import get_score_color, get_score_label, get_score_tone
from frontend.components.ui import badge_html, render_section_header


# Component max scores match backend/core/config.py SCORE_WEIGHTS.
COMPONENTS = [
    ("Formatting",        "formatting",        20),
    ("Keywords & Skills", "keywords",          25),
    ("Content Quality",   "content",           25),
    ("Skill Validation",  "skill_validation",  15),
    ("ATS Compatibility", "ats_compatibility", 15),
]


def display_overall_score(analysis: Dict[str, Any]) -> None:
    """Minimalist overall score panel with status badge and interpretation."""
    score = float(analysis.get("ATS_score", analysis.get("ats_score", 0)))
    interpretation = html.escape(analysis.get("interpretation", ""))
    text_color, _ = get_score_color(score)
    tone = get_score_tone(score)
    band = get_score_label(score)

    render_section_header("Analysis Results", "Overall ATS compatibility assessment")

    st.markdown(
        f"""
        <div class="ui-card" style="display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 20px; padding: 24px 28px;">
            <div>
                <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 8px;">
                    <span style="font-size: 13px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em; color: #667085;">Overall ATS Score</span>
                    {badge_html(band, tone)}
                </div>
                <p style="font-size: 14px; color: #667085; margin: 0; max-width: 600px;">{interpretation}</p>
            </div>
            <div style="text-align: right;">
                <span class="mono" style="font-size: 44px; font-weight: 600; color: {text_color}; line-height: 1;">{score:.0f}</span>
                <span class="mono" style="font-size: 18px; color: #98A2B3;">/100</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def display_score_breakdown(analysis: Dict[str, Any]) -> None:
    """Five category progress cards, one per scoring component."""
    component_scores = analysis.get("component_scores") or {}
    render_section_header("Score Breakdown", "Weighted performance across five evaluation dimensions")

    left, right = st.columns(2)
    for i, (label, key, max_score) in enumerate(COMPONENTS):
        value = float(component_scores.get(key, 0))
        percentage = (value / max_score) if max_score else 0.0
        bar_color = "#15803D" if percentage >= 0.8 else "#527DA8" if percentage >= 0.6 else "#DC2626"

        with left if i % 2 == 0 else right:
            st.markdown(
                f"""
                <div class="ui-card" style="padding: 16px 20px; margin-bottom: 12px;">
                    <div style="display: flex; justify-content: space-between; align-items: baseline;">
                        <span style="font-size: 14px; font-weight: 600; color: #17181C;">{label}</span>
                        <span class="mono" style="font-size: 14px; font-weight: 600; color: #17181C;">{value:.0f}<span style="color: #98A2B3;">/{max_score}</span></span>
                    </div>
                    <div class="ui-progress-track">
                        <div class="ui-progress-fill" style="width: {min(max(percentage * 100, 0), 100):.1f}%; background-color: {bar_color};"></div>
                    </div>
                    <div class="mono" style="font-size: 12px; color: #667085;">{percentage * 100:.0f}% of category weight</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
