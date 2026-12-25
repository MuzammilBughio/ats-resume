import html
from typing import Any, Dict, List

import streamlit as st

from frontend.components._helpers import get_severity_style
from frontend.components.ui import badge_html, render_section_header


SEVERITY_ORDER = ["critical", "high", "medium", "low"]
SEVERITY_TONE = {"critical": "error", "high": "error", "medium": "warning", "low": "success"}


def _group_by_severity(issues: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
    grouped: Dict[str, List[Dict[str, Any]]] = {level: [] for level in SEVERITY_ORDER}
    for issue in issues:
        level = (issue.get("severity_level") or "low").lower()
        grouped.setdefault(level, []).append(issue)
    return grouped


def _render_issue(issue: Dict[str, Any]) -> None:
    severity = (issue.get("severity_level") or "low").lower()
    label, text_color, _ = get_severity_style(severity)
    tone = SEVERITY_TONE.get(severity, "neutral")
    title = html.escape(issue.get("issue_title", "Untitled issue"))
    impact = html.escape(issue.get("ats_impact", ""))
    explanation = issue.get("explanation", "")
    where = issue.get("where_it_appears", "")
    how_to_fix = issue.get("how_to_fix", "")
    action_items = issue.get("action_items") or []
    example = issue.get("example_improvement", "")

    st.markdown(
        f"""
        <div class="ui-card" style="border-left: 3px solid {text_color}; padding: 14px 18px; margin-bottom: 8px;">
            <div style="display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px;">
                <span style="font-size: 14px; font-weight: 600; color: #17181C;">{title}</span>
                {badge_html(label, tone)}
            </div>
            <div style="font-size: 13px; color: #667085; margin-top: 4px;">{impact}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.expander("View Details", expanded=False):
        if explanation:
            st.markdown(f"**What's happening:** {explanation}")
        if where:
            st.markdown(f"**Where it appears:** {where}")
        if how_to_fix:
            st.markdown(f"**How to fix:** {how_to_fix}")
        if action_items:
            st.markdown("**Action items:**")
            for item in action_items:
                st.markdown(f"- {item}")
        if example:
            st.markdown("**Example improvement:**")
            st.code(example, language="text")


def display_detailed_feedback(analysis: Dict[str, Any]) -> None:
    issues = analysis.get("detailed_feedback") or []
    if not issues:
        return  # backend produced no per-issue feedback this run

    render_section_header("Detailed Feedback", f"{len(issues)} issue(s) flagged — grouped by severity")

    grouped = _group_by_severity(issues)
    for level in SEVERITY_ORDER:
        items = grouped.get(level, [])
        if not items:
            continue
        st.markdown(f"#### {level.title()} ({len(items)})")
        for issue in items:
            _render_issue(issue)
