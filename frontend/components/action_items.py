import html
from typing import Any, Dict, List, Tuple

import streamlit as st
from frontend.components.ui import badge_html, render_section_header


SEVERITY_RANK = {"critical": 0, "high": 1, "medium": 2, "low": 3}
SEVERITY_TONE = {"critical": "error", "high": "error", "medium": "warning", "low": "success"}


def _collect_action_items(analysis: Dict[str, Any]) -> List[Tuple[str, str, str]]:
    """Return list of (severity, source_title, action_text)."""
    items: List[Tuple[str, str, str]] = []

    for issue in analysis.get("detailed_feedback") or []:
        level = (issue.get("severity_level") or "low").lower()
        title = issue.get("issue_title", "")
        for action in issue.get("action_items") or []:
            items.append((level, title, action))

    if not items:
        for suggestion in analysis.get("suggestions") or []:
            items.append(("medium", "General", suggestion))

    items.sort(key=lambda row: SEVERITY_RANK.get(row[0], 99))
    return items


def display_action_items(analysis: Dict[str, Any]) -> None:
    items = _collect_action_items(analysis)
    if not items:
        return

    render_section_header("Action Items", "Prioritized remediation steps sorted by urgency")

    rows_html = []
    for level, source, action in items:
        tone = SEVERITY_TONE.get(level, "neutral")
        rows_html.append(
            f"""
            <div style="display: flex; align-items: flex-start; gap: 12px; padding: 12px 0; border-bottom: 1px solid #EEF0F3;">
                <div style="flex-shrink: 0; padding-top: 2px;">{badge_html(level.title(), tone)}</div>
                <div style="font-size: 14px; color: #17181C; line-height: 1.5;">
                    <span style="font-weight: 600;">{html.escape(source)}</span>
                    <span style="color: #667085;"> — {html.escape(action)}</span>
                </div>
            </div>
            """
        )

    st.markdown(
        f'<div class="ui-card" style="padding: 8px 20px;">{"".join(rows_html)}</div>',
        unsafe_allow_html=True,
    )
