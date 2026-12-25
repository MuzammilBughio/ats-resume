import html
import re
from typing import Any, Dict, List, Tuple

import streamlit as st

from frontend.components.ui import render_section_header

SEVERITY_RANK = {
    "critical": 0,
    "high": 1,
    "medium": 2,
    "low": 3,
}


def _clean_text(value):
    """Remove HTML tags without requiring BeautifulSoup."""
    text = html.unescape(str(value or ""))
    text = re.sub(r"<[^>]*>", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _collect_action_items(
    analysis: Dict[str, Any]
) -> List[Tuple[str, str, str]]:
    items = []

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


def display_action_items(analysis):
    items = _collect_action_items(analysis)

    render_section_header(
        "Action Items",
        "Practical steps to improve your resume",
    )

    if not items:
        st.info("No action items available.")
        return

    for level, source, action in items:
        clean_source = _clean_text(source)
        clean_action = _clean_text(action)

        with st.container(border=True):
            st.caption(level.upper())
            if clean_source:
                st.markdown(f"**{clean_source}**")
            st.write(clean_action)
